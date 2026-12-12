# AI Notes — Mistakes Caught & Manual Decisions

## 3 Places Where the AI Got Something Wrong or Sub-Optimal (and How I Caught & Fixed It)

1. **SQLite connection leak on Windows (`with sqlite3.connect(...) as conn:`)**
   - *What happened*: `order_desk/db.py` initially used `with sqlite3.connect(DB_PATH) as conn:`. In Python's `sqlite3`, the context manager commits/rolls back transactions on exit but **does not close the connection**.
   - *How I caught it*: Running `unittest` on Windows raised `ResourceWarning: unclosed database` and `PermissionError: [WinError 32]` when cleaning up the temporary test DB directory.
   - *Fix*: Wrapped `get_connection()` in `@contextmanager` with `try ... finally: conn.close()`, which eliminated all warnings and file-lock errors.

2. **BM25 matching off-topic queries via English stopwords**
   - *What happened*: Pure BM25 tokenization initially included common stopwords (`"the"`, `"who"`, `"won"`), causing `"Who won the IPL?"` to match a KB entry simply because `"the"` appeared in the KB.
   - *How I caught it*: Unit test `test_off_topic_returns_fallback_with_zero_tokens` failed with `AssertionError` because `retrieve_top_k` returned a non-empty list.
   - *Fix*: Added a `STOPWORDS` filter inside `_tokenize()` in `brew_buddy/optimized.py` so off-topic queries score `0.0` and trigger the zero-token `OFF_TOPIC_FALLBACK`.

3. **Outdated Groq model IDs (`llama-3.3-70b-versatile` / `llama-3.1-8b-instant`)**
   - *What happened*: Initial scaffolding used older Llama model IDs and historical pricing estimates, whereas Groq's current self-serve Production lineup uses `openai/gpt-oss-120b` and `openai/gpt-oss-20b` with published per-1M-token rates.
   - *How I caught it*: Pre-release audit against Groq's current documentation/pricing.
   - *Fix*: Updated `.env.example`, `groq_client.py`, `evaluate.py`, and `README.md` to use `openai/gpt-oss-120b` and `openai/gpt-oss-20b` with verified pricing and added `list_available_models()` to query `/v1/models`.

*(Also caught during implementation: naive order-status regex could swallow damaged/leaked complaints; added an exclusion guard for damage/refund/cancel keywords.)*

## 1 Decision Made Against the AI's Suggestion

- **Pure Python BM25 + `httpx` instead of `rank-bm25` / `langchain` / `groq` SDK** *(Please review & confirm this reflects your own choice)*:
  - *Why*: Keeping `requirements.txt` to 4 minimal packages (`fastapi`, `uvicorn`, `python-dotenv`, `httpx`) avoids dependency bloat, works cleanly on Python 3.14, and makes every line of retrieval and API handling transparent to explain in the 60-minute live interview.
