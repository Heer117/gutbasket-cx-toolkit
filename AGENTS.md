# AGENTS.md — Gutbasket CX Toolkit

## Project Overview
This repository (`gutbasket-cx-toolkit`) is a take-home assignment for the Associate Software Engineer Internship. It models internal & customer-facing tooling for a D2C coffee brand ("Daily Brew"):
1. **Brew Buddy** (Part B): Cost-optimized AI customer assistant with retrieval, order-status fast path, model routing, and response caching, benchmarked against `brew_buddy/baseline.py`.
2. **Order Desk** (Part C): Internal "Where is my order?" support lookup and ticket-reply tool backed by SQLite + FastAPI + vanilla HTML/CSS/JS.

## Repository Structure
- `kb/`: Knowledge base entries (`kb-001.md` to `kb-018.md`).
- `eval/`: `questions.txt` (15 eval questions), `expected.md`, `manual_evaluation_sheet.md`, and JSON benchmark outputs.
- `brew_buddy/`: `baseline.py` (starter code preserved), `groq_client.py`, `optimized.py`, `evaluate.py`.
- `data/`: `orders.csv`, `tickets.csv`, and generated `order_desk.db` (SQLite, git-ignored).
- `scripts/generate_data.py`: Deterministically generates 1,000 orders and 27 tickets while preserving sample rows.
- `order_desk/`: `db.py` (SQLite schema, B-tree indexes, parameterized queries) and `templates.py` (status-based reply templates).
- `app.py`: Full FastAPI entrypoint serving Order Desk API, Brew Buddy API, `/health`, and `static/` frontend.
- `main.py`: Minimal Milestone 1 health/status entrypoint.
- `static/`: Vanilla HTML, CSS, and JS dashboard.
- `tests/`: `unittest` suites for Brew Buddy and Order Desk.

## Conventions & Rules
- **Do not** commit `.env` or hardcode API keys. Always use `.env.example` as the template.
- **Do not** discard or break `brew_buddy/baseline.py` — it must remain runnable and comparable against `optimized.py`.
- Keep dependencies minimal (`fastapi`, `uvicorn`, `python-dotenv`, `httpx`).
- Avoid heavy frontend frameworks; use clean, responsive HTML/CSS/JS.
- All database queries in `order_desk/db.py` must use parameterized SQL (`?` placeholders) and close connections cleanly.
- Never invent order statuses, tracking numbers, delivery dates, or benchmark metrics.

## Environment Variables
- `GROQ_API_KEY`: GroqCloud API key (kept in `.env`, never committed).
- `GROQ_BASELINE_MODEL`: Default `openai/gpt-oss-120b`.
- `GROQ_FAST_MODEL`: Default `openai/gpt-oss-20b`.

## How to Run (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env  # Add your GROQ_API_KEY

python scripts/generate_data.py
uvicorn app:app --reload
python -m unittest discover -s tests -v
python -m brew_buddy.evaluate
```
