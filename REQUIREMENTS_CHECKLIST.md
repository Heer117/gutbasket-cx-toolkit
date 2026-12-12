# Requirements Checklist — Gutbasket CX Toolkit

Status values: `Verified` | `Implemented but not verified` | `Incomplete` | `Blocked` | `Requires my manual action`

## Deliverable & Process Requirements
| ID | Requirement | Status | Notes |
|---|---|---|---|
| PROC-01 | `AGENTS.md` at repo root | Verified | Updated with final structure, models, and PowerShell commands |
| PROC-02 | `/ai-logs` folder with exported AI session transcripts | Requires my manual action | Export your Antigravity/AI session logs into `ai-logs/` |
| PROC-03 | `AI_NOTES.md` (3 AI mistakes caught + 1 manual decision) | Requires my manual action | Drafted from real session fixes; review & confirm your manual decision |
| PROC-04 | `README.md` (<5 min setup, Part B table, Part C scaling, next steps) | Incomplete | Complete except Part B benchmark table (pending live run) |
| PROC-05 | `.env.example` with placeholders only (no secrets committed) | Verified | Verified no `.env` or secret keys in repo |
| PROC-06 | 5-minute max Loom / screen recording | Requires my manual action | `DEMO_SCRIPT.md` prepared; record and upload |

## Part B (Mandatory): Brew Buddy
| ID | Requirement | Status | Notes |
|---|---|---|---|
| BB-01 | `/kb` folder with 5 given entries + 10–15 new entries | Verified | 18 entries (`kb-001.md`–`kb-018.md`) verified by unit tests |
| BB-02 | `baseline.py` intact with real LLM `call_llm` + `results_baseline.json` | Verified | Ran on all 15 questions with `openai/gpt-oss-120b` (0 failures) |
| BB-03 | `eval/questions.txt` (15 questions incl. tricky cases) + `eval/expected.md` | Verified | 15 questions & 15 expectations verified by unit tests |
| BB-04 | Cost optimization (Retrieval / Routing / Skip-LLM / Caching) | Verified | BM25 + Hinglish expansion, order-status fast path, routing, cache, safety/off-topic tested |
| BB-05 | Benchmark comparison table + cost formula in `README.md` | Requires my manual action | Token/cost/latency measured (0 failures); confirm manual quality scores in `eval/manual_evaluation_sheet.md` |
| BB-06 | Bonus: Dubai multi-country support plan/config | Verified | Documented in `README.md` |

## Part C (Chosen Optional): Order Desk
| ID | Requirement | Status | Notes |
|---|---|---|---|
| OD-01 | Preserve sample `orders.csv` & `tickets.csv`, grow `orders.csv` to ~1,000 rows | Verified | 1,000 orders + 27 tickets with all sample rows preserved |
| OD-02 | Search by phone, order ID, or AWB (customer orders newest first) | Verified | Indexed SQLite lookup + unit/API tests passing |
| OD-03 | Open tickets: latest order + editable status-based suggested reply | Verified | `templates.py` + editable UI + `POST /api/tickets/{id}/reply` |
| OD-04 | Flags: shipped >7 days not delivered, and >1 open ticket | Verified | Verified via `_is_delayed` & `multi_open_tickets` tests |
| OD-05 | Simple web UI or CLI | Implemented but not verified | Responsive HTML/CSS/JS UI served by `app.py` (HTTP verified; live browser click-through pending Chrome remote debugging) |
| OD-06 | 1-lakh orders scaling answer in `README.md` (SQLite bonus) | Verified | Documented in `README.md` with B-tree index explanation |
