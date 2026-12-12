"""Shared Groq Chat Completions client using httpx."""

import os
import time
from pathlib import Path
import httpx
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELS_URL = "https://api.groq.com/openai/v1/models"
DEFAULT_BASELINE_MODEL = "openai/gpt-oss-120b"
DEFAULT_FAST_MODEL = "openai/gpt-oss-20b"

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
DEFAULT_MAX_RETRIES = 4
DEFAULT_BACKOFF_BASE_S = 2.0
MAX_BACKOFF_S = 30.0
MAX_RETRY_AFTER_S = 60.0


class GroqClientError(RuntimeError):
    """Raised when the Groq API key is missing or an API/network request fails."""


def _get_api_key() -> str:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_api_key_here":
        raise GroqClientError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your Groq API key."
        )
    return api_key


def _compute_retry_delay(headers: httpx.Headers | dict | None, attempt: int) -> float:
    """Use Retry-After header when numeric and valid; otherwise bounded exponential backoff."""
    if headers:
        raw = headers.get("retry-after") or headers.get("Retry-After")
        if raw is not None:
            try:
                seconds = float(str(raw).strip())
                if seconds > 0:
                    return min(seconds, MAX_RETRY_AFTER_S)
            except ValueError:
                pass
    return min(DEFAULT_BACKOFF_BASE_S * (2 ** attempt), MAX_BACKOFF_S)


def list_available_models() -> list[str]:
    """Query Groq's authenticated /models endpoint and return sorted model IDs."""
    api_key = _get_api_key()
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(GROQ_MODELS_URL, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        return sorted(item["id"] for item in data.get("data", []) if "id" in item)
    except httpx.HTTPStatusError as exc:
        raise GroqClientError(f"Failed to list Groq models (HTTP {exc.response.status_code}).") from exc
    except httpx.RequestError as exc:
        raise GroqClientError(f"Network error listing Groq models: {exc}") from exc


def call_groq_chat(
    system: str,
    user: str,
    model: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 256,
    max_retries: int = DEFAULT_MAX_RETRIES,
) -> tuple[str, int, int]:
    """Call Groq's OpenAI-compatible chat endpoint with bounded retries on 429/5xx."""
    api_key = _get_api_key()
    chosen_model = model or os.getenv("GROQ_BASELINE_MODEL", DEFAULT_BASELINE_MODEL)
    payload = {
        "model": chosen_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    data = None
    with httpx.Client(timeout=30.0) as client:
        for attempt in range(max_retries + 1):
            try:
                resp = client.post(GROQ_API_URL, json=payload, headers=headers)
                if resp.status_code in RETRYABLE_STATUS_CODES:
                    if attempt < max_retries:
                        time.sleep(_compute_retry_delay(resp.headers, attempt))
                        continue
                    if resp.status_code == 429:
                        raise GroqClientError(
                            f"Groq rate limit exceeded (HTTP 429) after {max_retries} retries."
                        )
                    raise GroqClientError(
                        f"Groq API returned HTTP {resp.status_code} for model '{chosen_model}' after {max_retries} retries."
                    )

                resp.raise_for_status()
                data = resp.json()
                break
            except httpx.HTTPStatusError as exc:
                code = exc.response.status_code
                if code == 401:
                    raise GroqClientError("Invalid GROQ_API_KEY (HTTP 401).") from exc
                raise GroqClientError(
                    f"Groq API returned HTTP {code} for model '{chosen_model}': {exc.response.text[:200]}"
                ) from exc
            except httpx.TimeoutException as exc:
                if attempt < max_retries:
                    time.sleep(_compute_retry_delay(None, attempt))
                    continue
                raise GroqClientError(f"Groq API request timed out: {exc}") from exc
            except httpx.RequestError as exc:
                raise GroqClientError(f"Network error calling Groq API: {exc}") from exc
            except ValueError as exc:
                raise GroqClientError(f"Unexpected Groq API response format: {exc}") from exc

    try:
        answer_text = data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise GroqClientError(f"Missing completion text in Groq response: {exc}") from exc

    usage = data.get("usage", {})
    input_tokens = int(usage.get("prompt_tokens", 0))
    output_tokens = int(usage.get("completion_tokens", 0))
    return answer_text, input_tokens, output_tokens
