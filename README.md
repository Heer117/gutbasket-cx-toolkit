# Gutbasket CX Toolkit (`gutbasket-cx-toolkit`)

Internal and customer-facing CX toolkit for **Daily Brew** (Associate Software Engineer Internship take-home assignment):
1. **Part B (Mandatory) — Brew Buddy**: Cost-optimized AI customer assistant compared against `brew_buddy/baseline.py`.
2. **Part C (Chosen Optional) — Order Desk**: Internal "Where is my order?" support lookup & ticket-reply dashboard backed by **SQLite** + **FastAPI** + vanilla HTML/CSS/JS.

---

## Run in Under 5 Minutes

### 1. Install dependencies
```bash
cd gutbasket-cx-toolkit
pip install -r requirements.txt
```

### 2. Configure Groq API key (for Brew Buddy)
```bash
cp .env.example .env
# Edit .env and set GROQ_API_KEY=gsk_...
```

### 3. Generate data & start the Order Desk + Brew Buddy web app
```bash
python scripts/generate_data.py
uvicorn app:app --reload
```
Open **http://127.0.0.1:8000** in your browser.
- **Order Desk** tab: Search by phone (`9876500011`), order ID (`DB10231`), or AWB (`DL883201`), inspect delayed/multi-ticket flags, and edit/send suggested replies.
- **Brew Buddy** tab: Test the optimized assistant interactively.

### 4. Run the Part B Benchmark (15 Questions)
```bash
python -m brew_buddy.evaluate
```
This runs both `brew_buddy/baseline.py` and `brew_buddy/optimized.py` on `eval/questions.txt`, saves `eval/results_baseline.json` and `eval/results_optimized.json`, and prints the comparison table.

---

## Part B: Brew Buddy Results

### Optimization Strategy
Why we chose a layered approach (`brew_buddy/optimized.py`):
1. **Skip LLM on order-status queries**: Tracking/delivery status questions ("where is my order", "my order hasn't arrived") are detected via regex—excluding damage/refund complaints—and answered with a deterministic handover message (`0` tokens).
2. **BM25 Retrieval + Hinglish Synonym Expansion**: Instead of sending all 18 KB entries (~750+ tokens) on every call, only the top 3 relevant entries are injected into a concise prompt. A lightweight Hinglish map (`kitne`, `din`, `chalega`, `garam`, `pani`, `ghul`) ensures Hinglish questions still match English KB entries.
3. **Model Routing**: Routine lookups route to `llama-3.1-8b-instant`; medical/health-safety and angry/damage complaints route to `llama-3.3-70b-versatile`.
4. **Normalized Response Cache**: Repeated or near-identical questions are served from `brew_buddy/cache.json` (`0` tokens).

### Cost Formula
Using Groq published per-1M-token rates (USD) at `1 USD = ₹85`:
- `llama-3.3-70b-versatile`: `$0.59 / 1M` input tokens, `$0.79 / 1M` output tokens
- `llama-3.1-8b-instant`: `$0.05 / 1M` input tokens, `$0.08 / 1M` output tokens

```
Cost per query (₹) = ((input_tokens / 1,000,000) * input_usd_rate + (output_tokens / 1,000,000) * output_usd_rate) * 85
Est. cost per 1,000 questions (₹) = (sum of query costs / 15) * 1,000
```

### Benchmark Table
*(Run `python -m brew_buddy.evaluate` with your `GROQ_API_KEY` in `.env` and paste the printed numbers + manual `eval/expected.md` scores below before submitting.)*

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (₹) | Avg latency (s) | Good answers (out of 15) |
|---|---:|---:|---:|---:|---:|
| Baseline (`llama-3.3-70b-versatile`, full KB) | *run evaluate.py* | *run evaluate.py* | *run evaluate.py* | *run evaluate.py* | *score vs eval/expected.md* |
| Optimized (BM25 + Fast Path + Routing) | *run evaluate.py* | *run evaluate.py* | *run evaluate.py* | *run evaluate.py* | *score vs eval/expected.md* |

### Part B Bonus: Supporting Dubai Without Copy-Pasting
To launch in Dubai (different delivery SLAs, AED pricing, English/Arabic), separate **market configuration** from **code and shared product facts**:
1. Keep shared brewing/storage/caffeine entries in `kb/common/` and move market-specific entries (delivery times, shipping fees, currency/offers, support hours) into `kb/markets/in.json` and `kb/markets/ae.json` (plus a `config/markets.json` defining `currency: "AED"`, `delivery_sla: "1–2 days"`, `languages: ["en", "ar"]`).
2. Pass `market="ae"` and `lang="ar"|"en"` at request time so the retriever loads `common + markets/{market}` and the system prompt instructs the model to reply in the customer's language using that market's currency and SLA.

---

## Part C: Order Desk Scaling (1 Lakh Orders)

**If Daily Brew had 1 lakh (100,000) orders, would search still be fast?**
- **Yes, with SQLite B-tree indexes** (implemented in `order_desk/db.py`), which is why we chose SQLite over scanning `orders.csv` linearly on every request.
- A linear CSV scan is $O(N)$ per search (~100,000 rows parsed each time). With SQLite B-tree indexes on `orders(customer_phone, created_at DESC)`, `orders(order_id)` (`PRIMARY KEY`), and `orders(awb)`, exact lookups run in $O(\log N)$ (~17 comparisons for 100,000 rows, typically <1–2 ms) and return a customer's orders already sorted newest-first without an extra sort pass.
- Note: leading-wildcard `LIKE '%query%'` fallback cannot use a standard B-tree index; at 1 lakh+ rows we would use exact/prefix matching (`LIKE 'query%'`) or SQLite FTS5 for partial text search.

---

## What I'd Do Next With Another Week
1. **Automated LLM-as-a-Judge & CI Eval**: Add a script that scores `results_optimized.json` against `eval/expected.md` automatically on every prompt/KB change.
2. **Semantic + BM25 Hybrid Retrieval**: Add lightweight embeddings for paraphrased or typo-heavy Hinglish queries, while keeping the zero-token order-status fast path.
3. **Order Desk Audit Log & Live Courier Webhook**: Store ticket reply history with agent attribution and sync real-time Delhivery/BlueDart tracking status instead of static CSV status.
