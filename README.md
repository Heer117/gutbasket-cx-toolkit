# Gutbasket CX Toolkit (`gutbasket-cx-toolkit`)

Internal and customer-facing CX toolkit for **Daily Brew** (Associate Software Engineer Internship take-home assignment):
1. **Part B (Mandatory) — Brew Buddy**: Cost-optimized AI customer assistant compared against `brew_buddy/baseline.py`.
2. **Part C (Chosen Optional) — Order Desk**: Internal "Where is my order?" support lookup & ticket-reply dashboard backed by **SQLite** + **FastAPI** + vanilla HTML/CSS/JS.

---

## Architecture & Tech Stack
- **Backend**: Python 3.14, FastAPI, Uvicorn, SQLite3 (stdlib), `httpx`, `python-dotenv`.
- **Frontend**: Vanilla HTML5, CSS3, and JavaScript (`static/`).
- **LLM Provider**: GroqCloud Chat Completions API (`openai/gpt-oss-120b` for baseline/complex queries, `openai/gpt-oss-20b` for routine queries).

---

## Run in Under 5 Minutes

### 1. Create virtual environment & install dependencies (Windows PowerShell)
```powershell
cd gutbasket-cx-toolkit
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Configure Groq API key (for Brew Buddy LLM calls)
```powershell
Copy-Item .env.example .env
# Edit .env and set GROQ_API_KEY=your_key_here
```

### 3. Generate data & start the Order Desk + Brew Buddy web app
```powershell
python scripts/generate_data.py
uvicorn app:app --reload
```
Open **http://127.0.0.1:8000** in your browser (`GET /health` returns `{"status": "ok"}`):
- **Order Desk** tab: Search by phone (`9876500011`), order ID (`DB10231`), or AWB (`DL883201`), inspect delayed/multi-ticket flags, and edit/send suggested replies.
- **Brew Buddy** tab: Test the optimized assistant interactively.

### 4. Run Automated Tests & Part B Benchmark
```powershell
# Run unit and API tests
python -m unittest discover -s tests -v

# Run 15-question Part B benchmark (requires GROQ_API_KEY in .env)
python -m brew_buddy.evaluate
```
`evaluate.py` runs both `brew_buddy/baseline.py` and `brew_buddy/optimized.py` (cold cache) on `eval/questions.txt`, saves `eval/results_baseline.json` and `eval/results_optimized.json`, and prints the comparison table.

---

## Part B: Brew Buddy Results & Optimization

### Optimization Strategy (`brew_buddy/optimized.py`)
1. **Skip LLM on order-status queries**: Tracking/delivery status questions ("where is my order", "my order hasn't arrived") are detected via regex—excluding damage/refund/cancel complaints—and answered deterministically (`0` tokens).
2. **BM25 Retrieval + Hinglish Synonym Expansion**: Instead of sending all 18 KB entries on every call, only the top 3 relevant entries are injected into a concise prompt. Stopword filtering prevents off-topic matches, and `HINGLISH_SYNONYMS` maps common Hinglish terms (`kitne`, `din`, `chalega`, `garam`, `pani`, `ghul`) to English KB terms.
3. **Medical Safety & Off-Topic Guard**: Medical queries (`pregnancy`, `heart`, `medication`, etc.) always include `kb-003` and route to `openai/gpt-oss-120b`; queries with zero KB matches return a polite support-handover fallback (`0` tokens, zero hallucination).
4. **Model Routing**: Routine lookups route to `openai/gpt-oss-20b`; medical/health-safety and angry/damage complaints route to `openai/gpt-oss-120b`.
5. **Normalized Response Cache**: Repeated or near-identical questions are served from `brew_buddy/cache.json` (`0` tokens). Cold-cache mode (`use_cache=False`) is used during benchmarking so caching does not distort retrieval/routing savings.

### Cost Formula & Pricing Assumptions
Using GroqCloud published pay-as-you-go rates (USD per 1M tokens) converted at `1 USD = ₹85`:
- `openai/gpt-oss-120b`: `$0.15 / 1M` input tokens, `$0.60 / 1M` output tokens
- `openai/gpt-oss-20b`: `$0.075 / 1M` input tokens, `$0.30 / 1M` output tokens
- Deterministic fast-path / off-topic / cache responses: `$0.00` (`0` tokens)

*Note: Published API rates are used for apples-to-apples cost estimation; actual account billing may be ₹0 under Groq's free developer tier subject to rate limits.*

```text
Cost per query (₹) = ((input_tokens / 1,000,000) * input_usd_rate + (output_tokens / 1,000,000) * output_usd_rate) * 85
Est. cost per 1,000 questions (₹) = (sum of 15 query costs / 15) * 1,000
```

### Benchmark Table
Measured on all 15 questions in `eval/questions.txt` (`python -m brew_buddy.evaluate`, cold cache, 0 failed calls after adding HTTP 429/5xx retry handling; initial rate-limited run preserved in `eval/results_*_run1.json`):

| Version | Model(s) | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (₹) | Avg latency (s) | Good answers (out of 15) |
|---|---|---:|---:|---:|---:|---:|
| Baseline (Full KB) | `openai/gpt-oss-120b` | 1091.2 | 165.5 | ₹22.35 | 3.52 | *pending manual confirmation* |
| Optimized (Cold Cache) | `openai/gpt-oss-20b` / `120b` / `none` | 237.7 | 111.5 | ₹5.48 | 0.74 | *pending manual confirmation* |

- **Input tokens**: reduced by **78.2%** (`1091.2` → `237.7`).
- **Estimated cost per 1,000 questions**: reduced by **75.5%** (`₹22.35` → `₹5.48`).
- **Average latency**: reduced by **79.0%** (`3.52s` → `0.74s`).

### Part B Bonus: Supporting Dubai Without Copy-Pasting
To launch in Dubai (different delivery SLAs, AED pricing, English/Arabic), separate **market configuration** from **code and shared product facts**:
1. Keep shared brewing/storage/caffeine entries in `kb/common/` and move market-specific entries into `kb/markets/in.json` and `kb/markets/ae.json` alongside a `config/markets.json` (`currency`, `delivery_sla`, `languages`).
2. Pass `market="ae"` and `lang="ar"|"en"` at request time so the retriever loads `common + markets/{market}` and the system prompt instructs the model to reply in the requested language using that market's currency and SLA.

---

## Part C: Order Desk Scaling (1 Lakh Orders)

**If Daily Brew had 1 lakh (100,000) orders, would search still be fast?**
- **Yes, with SQLite B-tree indexes** (`order_desk/db.py`), which is why SQLite is used instead of scanning `orders.csv` linearly on every request.
- A linear CSV scan is $O(N)$ per search. With SQLite B-tree indexes on `orders(customer_phone, created_at DESC)`, `orders(order_id)` (`PRIMARY KEY`), and `orders(awb)`, exact lookups run in $O(\log N)$ (~17 comparisons for 100,000 rows, typically <1–2 ms) and return a customer's orders already sorted newest-first without an extra sort pass.
- Note: the fallback `LIKE '%query%'` (used only if exact lookup finds 0 rows) cannot use a standard B-tree index; at 1 lakh+ rows, prefix matching (`LIKE 'query%'`) or SQLite FTS5 should be used.

---

## Assumptions & Limitations
- **Delayed-shipment date assumption**: The supplied `orders.csv` schema contains `created_at` rather than a separate `shipped_at` column. To preserve the exact CSV schema, `_is_delayed()` flags orders with `status == 'shipped'` where `now - created_at > 7 days`. In production, a dedicated `shipped_at` timestamp should be stored.
- **Static CSV sync**: Order statuses are seeded from `orders.csv` rather than synced from live courier webhooks.
- **Hinglish vocabulary**: `HINGLISH_SYNONYMS` covers common coffee/storage/brewing terms rather than full Romanized Hindi.

---

## What I'd Improve With Another Week
1. **Dedicated `shipped_at` & Courier Webhooks**: Track dispatch timestamps separately from order creation and sync live Delhivery/BlueDart status updates.
2. **Automated CI Eval & LLM-as-a-Judge**: Score `results_optimized.json` against `eval/expected.md` automatically on every KB or prompt change.
3. **Hybrid Semantic + BM25 Retrieval**: Add lightweight embeddings for paraphrased Hinglish queries while keeping the zero-token fast paths.
