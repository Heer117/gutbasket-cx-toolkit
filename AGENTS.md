# AGENTS.md — Gutbasket CX Toolkit

## Project Overview
This repository (`gutbasket-cx-toolkit`) is a take-home assignment for the Associate Software Engineer Internship. It models internal & customer-facing tooling for a D2C coffee brand ("Daily Brew"):
1. **Brew Buddy** (Part B): Cost-optimized AI customer assistant with retrieval, order-status fast path, and response caching, benchmarked against `baseline.py`.
2. **Order Desk** (Part C): Internal "Where is my order?" support lookup and ticket-reply tool backed by SQLite + FastAPI + vanilla HTML/CSS/JS.

## Repository Structure
- `kb/`: Markdown/YAML-style knowledge base entries (`kb-001.md` to `kb-018.md`).
- `eval/`: `questions.txt` (15 eval questions), `expected.md`, and JSON benchmark outputs.
- `brew_buddy/`: `baseline.py` (starter code, kept intact), `optimized.py`, `evaluate.py`.
- `data/`: `orders.csv`, `tickets.csv`, and generated `order_desk.db` (SQLite).
- `scripts/generate_data.py`: Generates ~1,000 realistic orders and tickets while preserving sample rows.
- `order_desk/`: `db.py` (SQLite schema, indexes, queries) and `templates.py` (status-based reply templates).
- `app.py`: FastAPI entrypoint serving Order Desk API, Brew Buddy API, and `static/` frontend.
- `static/`: Vanilla HTML, CSS, and JS dashboard.

## Conventions & Rules
- **Do not** commit `.env` or hardcode API keys. Always use `.env.example` as the template.
- **Do not** discard or break `brew_buddy/baseline.py` — it must remain runnable and comparable against `optimized.py`.
- Keep dependencies minimal: Python standard library + FastAPI + Uvicorn + httpx + python-dotenv + rank-bm25.
- Avoid heavy frontend frameworks; use clean, responsive HTML/CSS/JS.
- All database queries in `order_desk/db.py` must use parameterized SQL (`?` placeholders) and indexed columns.

## How to Run
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env  # Add your GROQ_API_KEY

# 3. Generate data & run Order Desk + Brew Buddy web app
python scripts/generate_data.py
uvicorn app:app --reload

# 4. Run Brew Buddy benchmark
python -m brew_buddy.evaluate
```
