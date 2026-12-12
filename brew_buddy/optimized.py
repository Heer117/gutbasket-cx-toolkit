"""Cost-optimized Brew Buddy assistant:
1. Order-status fast path (skip LLM, 0 tokens).
2. Normalized question cache (0 tokens on repeat queries).
3. BM25 retrieval with Hinglish synonym expansion (top-3 KB entries instead of full KB).
4. Model routing (fast 8B model for routine queries, 70B model for health/complaint queries).
"""

import glob
import json
import math
import os
import re
import time
from collections import Counter
from pathlib import Path

from brew_buddy.groq_client import (
    DEFAULT_BASELINE_MODEL,
    DEFAULT_FAST_MODEL,
    ROOT_DIR,
    GroqClientError,
    call_groq_chat,
)

CACHE_PATH = ROOT_DIR / "brew_buddy" / "cache.json"

CONCISE_SYSTEM_PROMPT = """You are Brew Buddy, Daily Brew's friendly coffee assistant.
Answer ONLY from the context below. Be concise. If the answer isn't in the context, say you aren't sure and offer to connect to support. Never give medical advice.

CONTEXT:
{context}
"""

ORDER_STATUS_REPLY = (
    "I can help get your order checked! Please share your order number (e.g., DB10231), "
    "and I'll connect you with our support team right away. "
    "(For reference, orders ship in 1–2 business days and delivery takes 3–7 business days depending on pin code.)"
)

# Hinglish -> English expansion map for retrieval
HINGLISH_SYNONYMS = {
    "kitne": ["how", "many", "days"],
    "kitna": ["how", "much"],
    "din": ["days", "long"],
    "chalega": ["last", "days", "finish", "storage", "fresh"],
    "khulne": ["opened", "opening"],
    "baad": ["after"],
    "garam": ["hot"],
    "thanda": ["cold"],
    "pani": ["water"],
    "doodh": ["milk"],
    "ghul": ["dissolve", "dissolves"],
    "hota": ["contains", "has"],
    "kya": ["what"],
    "kab": ["when"],
    "aayega": ["arrive", "delivery"],
}

ORDER_STATUS_PATTERNS = [
    r"\bwhere is my order\b",
    r"\border (?:hasn'?t|has not) arrived\b",
    r"\btrack(ing)? (my )?order\b",
    r"\border status\b",
    r"\bdelivery status\b",
    r"\bmera order\b",
    r"\border kab aayega\b",
]

MEDICAL_KEYWORDS = {
    "pregnant", "pregnancy", "heart", "medication", "medicine", "doctor",
    "blood pressure", "diabetes", "nursing", "breastfeeding", "bp",
}

COMPLEX_QUERY_KEYWORDS = MEDICAL_KEYWORDS | {
    "allergy", "leaked", "damaged", "broken", "refund",
    "ridiculous", "worst", "terrible", "angry", "complaint",
}

OFF_TOPIC_FALLBACK = (
    "I'm not sure about that — I can only answer questions about Daily Brew coffee, "
    "brewing, storage, offers, and orders using our knowledge base. "
    "Would you like me to connect you with our support team?"
)

API_ERROR_FALLBACK = (
    "Sorry, I'm having trouble connecting to my assistant service right now. "
    "Please try again in a moment or reach out to our support team for help."
)


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "do", "does",
    "for", "from", "has", "have", "he", "her", "his", "i", "if", "in", "into",
    "is", "it", "its", "me", "my", "no", "not", "of", "on", "or", "our", "she",
    "so", "that", "the", "their", "them", "there", "they", "this", "to", "us",
    "was", "we", "were", "what", "when", "where", "which", "who", "will", "with",
    "won", "would", "you", "your",
}


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    expanded = []
    for tok in tokens:
        if tok in HINGLISH_SYNONYMS:
            expanded.extend(HINGLISH_SYNONYMS[tok])
        elif tok not in STOPWORDS:
            expanded.append(tok)
    return expanded


def load_kb_entries() -> list[dict]:
    entries = []
    for path in sorted(glob.glob(str(ROOT_DIR / "kb" / "*"))):
        with open(path, encoding="utf-8") as f:
            raw = f.read().strip()
        entries.append({"id": Path(path).stem, "raw": raw, "tokens": _tokenize(raw)})
    return entries


def retrieve_top_k(query: str, entries: list[dict], k: int = 3) -> tuple[list[dict], float]:
    """Rank KB entries using BM25 and return (top_k_entries, top_score)."""
    q_tokens = _tokenize(query)
    if not q_tokens or not entries:
        return [], 0.0

    n_docs = len(entries)
    avg_dl = sum(len(e["tokens"]) for e in entries) / n_docs
    k1, b = 1.5, 0.75

    df = Counter()
    for e in entries:
        for t in set(e["tokens"]):
            df[t] += 1

    scored = []
    for e in entries:
        dl = len(e["tokens"])
        tf_map = Counter(e["tokens"])
        score = 0.0
        for qt in set(q_tokens):
            if qt not in tf_map:
                continue
            idf = math.log((n_docs - df[qt] + 0.5) / (df[qt] + 0.5) + 1.0)
            tf = tf_map[qt]
            denom = tf + k1 * (1 - b + b * (dl / avg_dl))
            score += idf * (tf * (k1 + 1)) / denom
        scored.append((score, e))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_score = scored[0][0] if scored else 0.0
    if top_score <= 0.0:
        return [], 0.0
    return [item[1] for item in scored[:k] if item[0] > 0.0], top_score


def is_order_status_query(question: str) -> bool:
    q = question.lower()
    # Do not short-circuit if customer reports damage/leak/refund
    if any(w in q for w in ("leak", "leaked", "damaged", "broken", "wrong", "refund", "cancel")):
        return False
    return any(re.search(pat, q) for pat in ORDER_STATUS_PATTERNS)


def is_medical_query(question: str) -> bool:
    q = question.lower()
    return any(kw in q for kw in MEDICAL_KEYWORDS)


def choose_model(question: str) -> str:
    q = question.lower()
    if any(kw in q for kw in COMPLEX_QUERY_KEYWORDS):
        return os.getenv("GROQ_BASELINE_MODEL", DEFAULT_BASELINE_MODEL)
    return os.getenv("GROQ_FAST_MODEL", DEFAULT_FAST_MODEL)


def _normalize_question(question: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", question.lower())).strip()


def _load_cache() -> dict:
    if CACHE_PATH.exists():
        with open(CACHE_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save_cache(cache: dict) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, ensure_ascii=False)


def answer(question: str, use_cache: bool = True) -> dict:
    start = time.time()
    norm_q = _normalize_question(question)

    # 1. Cache lookup
    if use_cache:
        cache = _load_cache()
        if norm_q in cache:
            return {
                "question": question,
                "answer": cache[norm_q]["answer"],
                "input_tokens": 0,
                "output_tokens": 0,
                "latency_s": round(time.time() - start, 4),
                "strategy": "cache_hit",
                "model": "none",
            }

    # 2. Order-status fast path (skip LLM)
    if is_order_status_query(question):
        result = {
            "question": question,
            "answer": ORDER_STATUS_REPLY,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_s": round(time.time() - start, 4),
            "strategy": "skip_llm_order_status",
            "model": "none",
        }
        if use_cache:
            cache = _load_cache()
            cache[norm_q] = {"answer": ORDER_STATUS_REPLY}
            _save_cache(cache)
        return result

    # 3. BM25 Retrieval (top-3 KB entries) + Medical safety guarantee
    entries = load_kb_entries()
    top_entries, top_score = retrieve_top_k(question, entries, k=3)
    if is_medical_query(question):
        safety_entry = next((e for e in entries if e["id"] == "kb-003"), None)
        if safety_entry and all(e["id"] != "kb-003" for e in top_entries):
            top_entries = [safety_entry] + top_entries[:2]

    # 4. Off-topic / no-match short-circuit (avoids hallucination & saves tokens)
    if not top_entries:
        result = {
            "question": question,
            "answer": OFF_TOPIC_FALLBACK,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_s": round(time.time() - start, 4),
            "strategy": "no_kb_match_fallback",
            "model": "none",
        }
        if use_cache:
            cache = _load_cache()
            cache[norm_q] = {"answer": OFF_TOPIC_FALLBACK}
            _save_cache(cache)
        return result

    context = "\n".join(e["raw"] for e in top_entries)

    # 5. Model routing + graceful API failure handling
    model = choose_model(question)
    try:
        text, tok_in, tok_out = call_groq_chat(
            system=CONCISE_SYSTEM_PROMPT.format(context=context),
            user=question,
            model=model,
        )
    except GroqClientError as exc:
        return {
            "question": question,
            "answer": API_ERROR_FALLBACK,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_s": round(time.time() - start, 4),
            "strategy": "api_error_fallback",
            "model": model,
            "error": str(exc),
        }

    if use_cache:
        cache = _load_cache()
        cache[norm_q] = {"answer": text}
        _save_cache(cache)

    return {
        "question": question,
        "answer": text,
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "latency_s": round(time.time() - start, 2),
        "strategy": f"bm25_top{len(top_entries)}_routed",
        "model": model,
    }


if __name__ == "__main__":
    questions_path = ROOT_DIR / "eval" / "questions.txt"
    out_path = ROOT_DIR / "eval" / "results_optimized.json"
    with open(questions_path, encoding="utf-8") as f:
        questions = [q.strip() for q in f if q.strip()]
    # Run with use_cache=False during cold benchmark so retrieval/routing savings are measured fairly
    results = [answer(q, use_cache=False) for q in questions]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("done:", len(results), "questions ->", out_path)
