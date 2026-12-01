# Initial independent critique: tag filter

Prompt received and review recorded UTC: 2026-12-01T07:37:09Z.
Reviewed commit: f28c8ed458ec1760e3f61810b49cd7ee5bee5be8 (task-b).
Baseline: 90c6327. Reviewer: independent critic agent, initial review (round 0).

Actual prompt: Review task-b against correctness, tests, clarity, maintainability; read docs/TASKS.md, main.py, conftest.py, README.md, test_tag_filter.py and diff baseline 90c6327..task-b. Do not edit implementation or commit. Give honest concrete findings with file/line references, priority, acceptance criteria and explicit signoff or request changes. Preserve actual critique and UTC outside the repo. Consider API documentation, response behavior, deterministic tests, scalability, and exact tag matching. Do not invent problems or pretend subsequent rounds occurred.

## Verdict: request changes (documentation)

P2 - Document the public query contract in README.md:13-16. The Endpoints section still lists only GET /recipes and GET /recipes/{id}; it does not tell API consumers about the newly implemented query. main.py:84-90 defines exact case-sensitive matching, distinguishes absent from explicitly empty tag, returns [] when no recipe matches, and preserves ascending id and recipe-object shape. Those decisions are visible only in source/tests/internal evidence. Acceptance: add a usable GET /recipes?tag=breakfast example and concise public documentation of those behaviors. Correct the setup comment README.md:8, which still says three tests although this branch has eleven. Validate docs against endpoint tests.

P3 - Record the deliberate full-scan tradeoff near main.py:86-90 or in developer-facing README documentation. Each filtered request fetches and decodes every recipe, including ingredients, before discarding non-matches. This is correct for the tiny starter and preserves SQLite portability; it is not a functional defect or grounds to demand a schema change. Acceptance if addressed: state that filtering is O(all stored recipe data) per request and explain when to consider database-side filtering or normalized/indexed tags. No premature optimization is requested.

## Correctness and tests

No implementation defect found. Python list membership performs exact whole-tag matching, preserves case, and handles SQL-like strings literally. The None check intentionally distinguishes omitted tag from tag=. Unfiltered response shape and id order remain unchanged. Tests cover the useful contract boundaries, and conftest.py gives each test its own temporary database. Existing test setup imports main before patching DB_PATH, but that behavior predates this diff; it is not a new tag-filter regression.

I independently ran C:/Users/Rasheed/Downloads/DDL/DLL6-7-8/week-08-recipe-box/.venv/Scripts/python.exe -m pytest -q in recipe-task-b: exit 0, 11 passed in 0.84s, one existing Starlette TestClient deprecation warning. Working tree was clean and HEAD matched the reviewed commit.

This is only the initial critique. No generator revision or later critic signoff has happened as of this record. A required number of rounds must not be achieved by inventing defects: subsequent review should assess actual revisions and may suggest justified follow-up improvements or sign off honestly.
