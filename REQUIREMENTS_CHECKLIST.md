# Requirements Checklist — Gutbasket CX Toolkit

Status values: `Not Started` | `In Progress` | `Blocked` | `Verified`

## Deliverable & Process Requirements
| ID | Requirement | Status | Notes |
|---|---|---|---|
| PROC-01 | `AGENTS.md` or `CLAUDE.md` at repo root | In Progress | Created; update as milestones progress |
| PROC-02 | `/ai-logs` folder with exported AI session transcripts | Not Started | `ai-logs/README.md` created; export logs before submission |
| PROC-03 | `AI_NOTES.md` (3 AI mistakes caught + 1 manual decision) | Not Started | Template created; populate with genuine session notes |
| PROC-04 | `README.md` (<5 min setup, Part B table, Part C scaling, next steps) | In Progress | Initial setup documented; results pending |
| PROC-05 | `.env.example` with placeholders only (no secrets committed) | Verified | Checked during Milestone 1 |
| PROC-06 | 5-minute max Loom / screen recording | Not Started | Record after all milestones complete |

## Part B (Mandatory): Brew Buddy
| ID | Requirement | Status | Notes |
|---|---|---|---|
| BB-01 | `/kb` folder with 5 given entries + 10–15 new entries | Not Started | Pending Milestone 2 verification |
| BB-02 | `baseline.py` intact with real LLM `call_llm` + `results_baseline.json` | Not Started | Pending Milestone 2 |
| BB-03 | `eval/questions.txt` (15 questions incl. tricky cases) + `eval/expected.md` | Not Started | Pending Milestone 2 |
| BB-04 | Cost optimization (Retrieval / Routing / Skip-LLM / Caching) | Not Started | Pending Milestone 3 |
| BB-05 | Benchmark comparison table + cost formula in `README.md` | Not Started | Requires `GROQ_API_KEY` |
| BB-06 | Bonus: Dubai multi-country support plan/config | Not Started | Optional |

## Part C (Chosen Optional): Order Desk
| ID | Requirement | Status | Notes |
|---|---|---|---|
| OD-01 | Preserve sample `orders.csv` & `tickets.csv`, grow `orders.csv` to ~1,000 rows | Not Started | Pending Milestone 4 |
| OD-02 | Search by phone, order ID, or AWB (customer orders newest first) | Not Started | Pending Milestone 4 |
| OD-03 | Open tickets: latest order + editable status-based suggested reply | Not Started | Pending Milestone 4 |
| OD-04 | Flags: shipped >7 days not delivered, and >1 open ticket | Not Started | Pending Milestone 4 |
| OD-05 | Simple web UI or CLI | Not Started | Pending Milestone 5 |
| OD-06 | 1-lakh orders scaling answer in `README.md` (SQLite bonus) | Not Started | Pending Milestone 4/6 |
