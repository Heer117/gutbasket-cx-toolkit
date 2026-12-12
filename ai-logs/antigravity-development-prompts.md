PROMPT-1:
You are acting as a senior software engineer and technical lead.

I am building a take-home assignment for the Associate Software Engineer Internship at Gutbasket.

Project name: Gutbasket CX Toolkit
Repository: gutbasket-cx-toolkit

The project will contain:
1. Brew Buddy — the AI customer assistance application.
2. Order Desk — the internal order lookup and support-ticket assistance application.

I have provided the original take-home assignment PDF and job description DOCX.

YOUR FIRST TASK IS ANALYSIS ONLY. DO NOT WRITE APPLICATION CODE YET.

1. Read both documents completely.
2. Extract every requirement, including mandatory, optional and bonus requirements.
3. Identify the exact requirements for each assignment part.
4. Identify the required deliverables, evaluation criteria and submission instructions.
5. Determine which optional assignment part is the most sensible to complete alongside mandatory Part B, considering the deadline and my skills.
6. Identify any starter files, datasets, APIs or external services required.
7. Propose a simple, maintainable architecture and technology stack.
8. Create a realistic implementation sequence prioritising working functionality.
9. Identify risks, dependencies and requirements that need clarification.
10. Prepare a requirement-tracking checklist.

Preferred technologies:
- Python
- FastAPI, if appropriate
- SQLite
- HTML, CSS and JavaScript
- A suitable LLM API, subject to actual availability and cost

Avoid unnecessary frameworks and overengineering.

Important:
- Do not invent requirements.
- Do not assume a feature is mandatory unless the assignment says so.
- Do not fabricate evaluation results.
- Do not start implementation until I approve the plan.

Present:
A. Requirement checklist.
B. Recommended assignment scope.
C. Architecture.
D. Proposed folder structure.
E. Development milestones.
F. Estimated effort and risks.

Wait for my approval before proceeding.

# Gutbasket CX Toolkit — Milestone 1: Project Initialisation

Act as a senior Python engineer working on the approved Gutbasket CX Toolkit project.

**Project:** Gutbasket CX Toolkit  
**Repository:** `gutbasket-cx-toolkit`

The architecture and implementation plan have already been reviewed and approved.

Your current responsibility is strictly **project scaffolding and environment setup**. Do not implement the actual Brew Buddy or Order Desk features yet.

PROMPT-2:

## 1. Project setup

Create the agreed folder structure, keeping the two modules logically separated:

- `brew_buddy/`
- `order_desk/`
- `kb/`
- `eval/`
- `data/`
- `scripts/`
- `tests/`
- `static/`
- `ai-logs/`

Create the necessary initial project files.

## 2. Configuration and documentation

Create:

- `requirements.txt` — only essential dependencies required for the approved architecture.
- `.gitignore` — exclude virtual environments, `.env` files, Python cache, test cache, IDE files and generated database files where appropriate.
- `.env.example` — placeholder variable names only. Never include real API keys or credentials.
- `AGENTS.md` — project-specific coding conventions, architecture boundaries, testing instructions, security rules and development workflow.
- `README.md` — project overview, prerequisites, environment setup, installation and run instructions.
- `REQUIREMENTS_CHECKLIST.md` — track each assignment requirement as Not Started, In Progress, Blocked or Verified.
- `AI_NOTES.md` — structure for documenting genuine AI assistance, mistakes identified and manual decisions.
- `ai-logs/README.md` — explain how genuine AI session logs will be stored.

Do not create fabricated AI transcripts, test results, benchmark results or completed requirement statuses.

## 3. Python environment

- Check the installed Python version.
- Create a project-local virtual environment named `.venv`.
- Activate it and install dependencies from `requirements.txt`.
- Ensure commands are appropriate for Windows PowerShell.
- Do not install unnecessary packages or modify global Python packages.

## 4. Minimal application entry point

Create a minimal FastAPI application with:

- A root endpoint returning a simple project status message.
- A `/health` endpoint returning a successful health response.

Do not implement business logic, LLM calls, database operations or frontend functionality yet.

## 5. Security and Git

- Ensure `.env` is ignored by Git.
- Ensure `.env.example` contains placeholders only.
- Check that no API keys, passwords or other secrets exist in the project.
- Inspect the existing Git repository before making changes.
- Preserve existing Git history, remotes and branches.
- Do not delete or overwrite existing user files without approval.
- Do not commit or push anything.

## 6. Verification

Actually execute and verify:

1. Python environment creation.
2. Dependency installation.
3. FastAPI application startup.
4. Root endpoint response.
5. Health endpoint response.
6. Git ignore behaviour.
7. Absence of exposed secrets.
8. Project folder structure.

Do not claim a check passed unless you actually executed it.

If a command fails, investigate and fix the issue before reporting completion. If it cannot be fixed, explain the exact error.

## 7. Final report

When finished, provide:

1. Folder tree.
2. Files created and their purpose.
3. Dependencies added and why.
4. Commands executed.
5. Verification results.
6. Security checks.
7. Git status, including modified and untracked files.
8. Any unresolved issues or decisions requiring my approval.

**Important boundaries:**

- Do not implement Part B or Part C features.
- Do not call any external LLM API.
- Do not generate synthetic datasets yet.
- Do not create fake evaluation metrics.
- Do not commit or push.
- Stop after project initialisation and wait for my review before proceeding to the next milestone.

PROMPT-3:

Now implement the mandatory Brew Buddy assignment.

Before coding, revisit the exact Brew Buddy requirements in the original assignment.

Work incrementally:

1. Inspect and preserve the supplied baseline implementation.
2. Prepare the knowledge base using the provided content and the permitted additional entries.
3. Implement the baseline assistant.
4. Integrate the selected LLM provider securely.
5. Implement the optimised retrieval approach.
6. Create the required 15-question evaluation dataset.
7. Run baseline and optimised implementations against the same questions.
8. Capture genuine token usage, latency and cost information.
9. Evaluate answer quality against the expected answers.
10. Implement medical safety, off-topic handling and graceful API failure behaviour.

Prioritise correctness and measurable results over complexity.

Do not invent measurements or claim improvements without evidence.

After each meaningful milestone:
- Run the relevant tests.
- Explain the implementation.
- Show changed files.
- Identify remaining requirements.
- Suggest a meaningful Git commit.

Do not begin the next major milestone until the current one is verified.

PROMPT-4:

Implement the selected order-support assignment as the Order Desk module of Gutbasket CX Toolkit.

Follow the exact original assignment requirements.

Implement in this order:

1. Inspect the supplied orders.csv and tickets.csv.
2. Design the database schema.
3. Import the supplied data without losing records.
4. Generate reproducible synthetic data if required.
5. Implement search by phone number, order ID and AWB.
6. Display relevant order and customer details.
7. Identify the latest order associated with an open support ticket.
8. Generate editable suggested replies for the required order statuses.
9. Highlight shipments delayed beyond the specified threshold.
10. Highlight customers with multiple open tickets.
11. Build a clean, responsive interface.
12. Add tests for normal and edge cases.

Do not automatically send customer messages.

Do not invent delivery dates, tracking details or order statuses.

Keep the code readable and explainable. Test every important workflow before marking it complete.

After each milestone, show the implementation, tests, changed files and proposed Git commit.

PROMPT-5:

Act as a strict senior software engineer reviewing this project before a hiring assessment.

Perform a complete audit against the original Gutbasket assignment and job description.

Check:

1. Every mandatory requirement is implemented.
2. Every selected optional requirement is implemented.
3. All important workflows work in the actual application.
4. All automated tests pass.
5. Error handling and input validation are correct.
6. API keys and sensitive information are protected.
7. The application starts from a clean environment.
8. README instructions are accurate.
9. AI_NOTES.md contains genuine observations.
10. AI session logs contain genuine records.
11. Baseline and optimised measurements are actual and reproducible.
12. Git history is meaningful and the working tree is clean.

Also prepare:
- A final requirement compliance table.
- A list of known limitations.
- A five-minute demonstration script.
- A technical interview explanation of the architecture.
- Likely live coding questions and suggested extensions.

Do not mark anything complete without evidence.

Do not fabricate test results, commits, logs or measurements.

Report any remaining blocker honestly.

Inspect the existing Gutbasket CX Toolkit code, especially `groq_client.py` and `brew_buddy/evaluate.py`.

The live benchmark encountered Groq HTTP 429 rate-limit errors (6 baseline failures and 2 optimized failures).

Implement a robust, minimal retry mechanism:
1. Retry HTTP 429 and transient 5xx errors.
2. Respect the Retry-After header when available.
3. Otherwise use bounded exponential backoff.
4. Set a sensible maximum retry count.
5. Do not log or expose API keys.
6. Preserve graceful error handling if retries are exhausted.

Add or update tests to verify:
- A 429 followed by success.
- A persistent 429 that eventually fails gracefully.
- A normal successful API response.

Do not change the system prompts, knowledge base, evaluation questions, models, optimization logic, or scoring criteria.

Preserve the existing first-run benchmark JSON files before running another benchmark. Then rerun the same 15 questions for baseline and optimized versions.

Report the actual results and any remaining failures. Do not fabricate successful answers or measurements.

