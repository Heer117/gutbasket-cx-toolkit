# 5-Minute Demo Script — Gutbasket CX Toolkit

*(You will record and upload this Loom/screen recording yourself; keep it under 5 minutes.)*

## 0:00 – 0:45 | Problem & Overall Architecture
- Show the repo structure (`brew_buddy/`, `order_desk/`, `kb/`, `eval/`, `data/`, `app.py`).
- Explain the two-module design:
  - **Part B (Brew Buddy)**: Cost-optimized AI assistant compared against `baseline.py`.
  - **Part C (Order Desk)**: Internal "Where is my order?" tool backed by SQLite + FastAPI + vanilla HTML/CSS/JS.

## 0:45 – 1:45 | Brew Buddy Demo & Optimization
- Open `http://127.0.0.1:8000` -> **Brew Buddy** tab.
- Run a product/Hinglish query (e.g., `"cold brew kitne din chalega?"`) and show that BM25 + Hinglish synonym expansion retrieves only the top 3 relevant KB entries and routes to `openai/gpt-oss-20b`.
- Run `"My order hasn't arrived yet, where is it?"` and show the **order-status fast path** returning a support handover with **`0` input / `0` output tokens**.

## 1:45 – 2:30 | Part B Benchmark Table
- Show the measured comparison table in `README.md` (`Baseline` vs `Optimized` across the 15 questions in `eval/questions.txt`).
- Highlight the reduction in avg input tokens, cost per 1,000 questions (₹), and latency while maintaining answer quality.

## 2:30 – 4:00 | Part C: Order Desk Workflow
- Switch to the **Order Desk** tab.
- Point out the summary cards (`1,000` orders, delayed shipments >7 days, multi-ticket customers).
- Search `9876500011` (Asha R): show all customer orders sorted **newest first** (`DB10233` packed, `DB10231` shipped >7 days ago) and the **2 Open Tickets** flag.
- Scroll to Open Support Tickets, edit a suggested reply, and click **Send Reply & Resolve** to show SQLite persistence.

## 4:00 – 5:00 | One Genuine AI Mistake Caught & Fixed
- Open `order_desk/db.py` or `brew_buddy/optimized.py` and walk through one real bug caught by tests (e.g., `with sqlite3.connect(...) as conn:` not closing connections on Windows until wrapped in `@contextmanager` + `conn.close()`, or BM25 matching `"Who won the IPL?"` on the stopword `"the"`).
