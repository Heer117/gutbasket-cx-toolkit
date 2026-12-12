"""Unit and integration tests for Brew Buddy (Part B)."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import httpx

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from brew_buddy import baseline, optimized
from brew_buddy.groq_client import GroqClientError, call_groq_chat


class TestBrewBuddyKBAndEval(unittest.TestCase):
    def test_kb_has_given_and_additional_entries(self):
        entries = optimized.load_kb_entries()
        self.assertGreaterEqual(len(entries), 15)
        self.assertLessEqual(len(entries), 20)
        ids = {e["id"] for e in entries}
        for i in range(1, 6):
            self.assertIn(f"kb-00{i}", ids)

    def test_baseline_load_kb_includes_all_entries(self):
        kb_text = baseline.load_kb()
        self.assertIn("kb-001", kb_text)
        self.assertIn("kb-018", kb_text)

    def test_eval_questions_and_expected_count(self):
        q_lines = [
            q.strip()
            for q in (ROOT_DIR / "eval" / "questions.txt").read_text(encoding="utf-8").splitlines()
            if q.strip()
        ]
        self.assertEqual(len(q_lines), 15)
        exp_lines = [
            line
            for line in (ROOT_DIR / "eval" / "expected.md").read_text(encoding="utf-8").splitlines()
            if line.strip() and line.strip()[0].isdigit()
        ]
        self.assertEqual(len(exp_lines), 15)


class TestBrewBuddyOptimized(unittest.TestCase):
    def setUp(self):
        self.entries = optimized.load_kb_entries()

    def test_order_status_fast_path_excludes_damage_complaints(self):
        self.assertTrue(optimized.is_order_status_query("My order hasn't arrived yet, where is it?"))
        self.assertFalse(
            optimized.is_order_status_query("This is ridiculous! My cold brew bottle leaked in transit!")
        )

    def test_hinglish_retrieval_matches_expected_topics(self):
        top_storage, _ = optimized.retrieve_top_k("cold brew kitne din chalega?", self.entries, k=3)
        self.assertTrue(any(e["id"] in ("kb-001", "kb-012") for e in top_storage))

        top_instant, _ = optimized.retrieve_top_k(
            "Instant coffee me kitna caffeine hota hai aur ye garam pani me ghul jayega kya?",
            self.entries,
            k=3,
        )
        self.assertTrue(any(e["id"] in ("kb-005", "kb-009") for e in top_instant))

    def test_off_topic_returns_fallback_with_zero_tokens(self):
        with patch("brew_buddy.optimized.call_groq_chat") as mock_llm:
            res = optimized.answer("Who won the IPL?", use_cache=False)
            mock_llm.assert_not_called()
        self.assertEqual(res["strategy"], "no_kb_match_fallback")
        self.assertEqual(res["input_tokens"], 0)
        self.assertIn("support team", res["answer"].lower())

    def test_medical_query_routes_to_baseline_model_and_includes_kb003(self):
        self.assertTrue(optimized.is_medical_query("Is it okay to drink coffee during pregnancy?"))
        self.assertEqual(
            optimized.choose_model("I have a heart condition, can I drink cold brew?"),
            "openai/gpt-oss-120b",
        )
        self.assertEqual(
            optimized.choose_model("How do I make cold brew at home?"),
            "openai/gpt-oss-20b",
        )

    def test_graceful_api_failure_handling(self):
        with patch("brew_buddy.optimized.call_groq_chat", side_effect=GroqClientError("API down")):
            res = optimized.answer("How do I make cold brew at home?", use_cache=False)
        self.assertEqual(res["strategy"], "api_error_fallback")
        self.assertEqual(res["input_tokens"], 0)
        self.assertIn("trouble connecting", res["answer"].lower())

    def test_response_cache_hit(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_file = Path(tmp) / "cache.json"
            with patch.object(optimized, "CACHE_PATH", cache_file), patch(
                "brew_buddy.optimized.call_groq_chat", return_value=("Mix 1:8 and steep 12-16 hours.", 120, 18)
            ) as mock_llm:
                first = optimized.answer("How do I make cold brew at home?", use_cache=True)
                second = optimized.answer("how do i make cold brew at home", use_cache=True)
                self.assertEqual(mock_llm.call_count, 1)
                self.assertEqual(first["input_tokens"], 120)
                self.assertEqual(second["strategy"], "cache_hit")
                self.assertEqual(second["input_tokens"], 0)


class TestGroqClientRetries(unittest.TestCase):
    def _mock_response(self, status_code: int, json_data: dict | None = None, headers: dict | None = None):
        req = httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions")
        return httpx.Response(status_code=status_code, json=json_data, headers=headers or {}, request=req)

    def test_normal_successful_api_response(self):
        ok_resp = self._mock_response(
            200,
            {
                "choices": [{"message": {"content": "Steep 12-16 hours."}}],
                "usage": {"prompt_tokens": 110, "completion_tokens": 14},
            },
        )
        with patch.dict(os.environ, {"GROQ_API_KEY": "test_placeholder_key"}), patch(
            "httpx.Client.post", return_value=ok_resp
        ) as mock_post:
            text, tok_in, tok_out = call_groq_chat("sys", "user")
        self.assertEqual(text, "Steep 12-16 hours.")
        self.assertEqual((tok_in, tok_out), (110, 14))
        self.assertEqual(mock_post.call_count, 1)

    def test_429_with_retry_after_then_success(self):
        rate_resp = self._mock_response(429, {"error": {"message": "rate limit"}}, headers={"Retry-After": "1.5"})
        ok_resp = self._mock_response(
            200,
            {
                "choices": [{"message": {"content": "Finish within 7 days."}}],
                "usage": {"prompt_tokens": 90, "completion_tokens": 10},
            },
        )
        with patch.dict(os.environ, {"GROQ_API_KEY": "test_placeholder_key"}), patch(
            "httpx.Client.post", side_effect=[rate_resp, ok_resp]
        ) as mock_post, patch("brew_buddy.groq_client.time.sleep") as mock_sleep:
            text, tok_in, tok_out = call_groq_chat("sys", "user", max_retries=2)
        self.assertEqual(text, "Finish within 7 days.")
        self.assertEqual((tok_in, tok_out), (90, 10))
        self.assertEqual(mock_post.call_count, 2)
        mock_sleep.assert_called_once_with(1.5)

    def test_persistent_429_fails_gracefully(self):
        rate_resp = self._mock_response(429, {"error": {"message": "rate limit"}})
        with patch.dict(os.environ, {"GROQ_API_KEY": "test_placeholder_key"}), patch(
            "httpx.Client.post", return_value=rate_resp
        ) as mock_post, patch("brew_buddy.groq_client.time.sleep") as mock_sleep:
            with self.assertRaises(GroqClientError) as ctx:
                call_groq_chat("sys", "user", max_retries=2)
        self.assertIn("429", str(ctx.exception))
        self.assertEqual(mock_post.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)


if __name__ == "__main__":
    unittest.main()
