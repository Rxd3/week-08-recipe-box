# Week 8: Agent Orchestration

Repository: https://github.com/Rxd3/week-08-recipe-box

## Baseline and concurrent agents

This extends the official Recipe Box starter from course commit
`2f802da97ea14f98847c8792a301ed9071e321af`. The original three tests passed
before implementation (`evidence/original-tests.json`). The clean local baseline
is `90c6327`; test fixtures use independent temporary SQLite databases.

The coordinator launched two independent native Codex subagents without waiting
for the first to finish. Each was assigned its own branch and Git worktree:

```powershell
git worktree add ../recipe-task-a -b task-a
git worktree add ../recipe-task-b -b task-b
```

| Agent | Native task identity | Worktree / branch | Actual implementation interval (UTC) | Initial commit |
| --- | --- | --- | --- | --- |
| A | `/root/recipe_shopping` | `recipe-task-a` / `task-a` | 07:34:13–07:35:43 | `8893f7c` |
| B | `/root/recipe_tags` | `recipe-task-b` / `task-b` | 07:34:21–07:35:43 | `f28c8ed` |

Date: 1 December 2026. These recorded intervals overlap by 82 seconds. They are
evidence of concurrent agent work, not a measured speedup over a sequential run.
Each agent's command JSON includes actual UTC start/end, output and exit status.
See `evidence/agent-a.md`, `agent-b.md`, their accompanying JSON records and
`worktree-inventory.json`. The runs were not sequential work presented as parallel.

Agent A implemented `GET /shopping-list?ids=1,2,3`, preserving first occurrence
order and deduplicating exact ingredient strings. It validates IDs, handles
unknown recipes and documents edge cases in `docs/shopping-list.md`. It added
23 test cases; its branch passed 26 tests including the original three.

Agent B implemented exact, case-sensitive `GET /recipes?tag=breakfast` filtering.
Omitting the parameter preserves existing behavior; an explicit empty parameter
matches an explicitly stored empty tag. Its eight new cases plus the originals
passed 11 tests. The full API contract and runnable example are in README.md.

Both agents touched main.py, so separate worktrees prevented accidental writes
to one another's checkout but could not eliminate logical or merge conflicts.
They used separate test files. Agent B reverted unrelated formatter changes to
reduce overlap; Agent A's formatting stayed confined to its branch. Git merged
both branches without a text conflict. The coordinator then applied consistent
formatting and ran all **34 tests together**, plus Black and Ruff; all passed.
The evidence is `combined-tests.json`, `final-black.json` and `final-ruff.json`.
No human UI observations are claimed.

## Generator–critic loop: two actual revisions

Generator: native agent `/root/recipe_tags`. Independent critic: native agent
`/root/recipe_critic`. Rubric: correctness, tests, clarity and maintainability.
The task was the tag filter already implemented on task-b.

| Stage | Commit | Actual review or revision |
| --- | --- | --- |
| Initial generator | `f28c8ed` | Working tag filter and eight passing tests. |
| Initial critic | reviewed `f28c8ed` | Requested public endpoint documentation and correction of stale test-count text; suggested documenting the full-scan tradeoff. No functional bug was claimed. |
| Revision 1 | `a636a7a` | Generator documented exact semantics, response shape and order, fixed README setup text and explained the deliberate full scan. |
| Critic round 1 | reviewed `a636a7a` | Signed off and suggested a nonblocking improvement: exercise nonempty ingredient preservation and provide a matching executable example. |
| Revision 2 | `08c3479` | Generator strengthened the full-response test with nonempty ingredients and added a matching PowerShell example, with actual TestClient API response evidence. |
| Final critic | reviewed `08c3479` | Independently reran 11 tests, parsed the PowerShell syntax and gave final signoff. |

The second revision was a real voluntary improvement after initial approval, not
an invented defect. Both requested revision rounds were carried out by the
generator and independently reviewed. No runtime behavior changed in the two
documentation/test revisions.

The actual requests, contemporaneous generator responses and critic reviews are
preserved in these files, in order:

1. `evidence/critic-round-0.md`
2. `evidence/generator-round-1.md` and `generator-round-1-tests.json`
3. `evidence/critic-round-1.md`
4. `evidence/generator-round-2.md`, `generator-round-2-api.json` and command logs
5. `evidence/critic-round-2.md`

The PowerShell example's syntax was checked by the critic. Its request and
response semantics were exercised through the actual local FastAPI TestClient
with an isolated database; there was no claim that the HTTP example ran against
an external server. Git history preserves each revision separately.

## Autonomy and supervision

The two implementation agents could inspect their starter, edit their task,
run checks and commit on their assigned branches. They could not merge, push or
create repositories. The critic could inspect, verify and write review records
outside the worktree, but could not change implementation code. The coordinator
selected task boundaries, reviewed evidence, passed critiques to the generator,
merged branches, ran combined checks and published the repository. Human
participation was reserved for account authorization and personal observations.

## Reproduce

```powershell
uv venv --python 3.12
uv pip sync --python .venv/Scripts/python.exe requirements-lock.txt
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m black --check main.py conftest.py test_main.py test_shopping_list.py test_tag_filter.py
.venv/Scripts/python.exe -m ruff check .
.venv/Scripts/python.exe -m uvicorn main:app --host 127.0.0.1
```

The pinned environment and GitHub workflow repeat the checks. One installed
Starlette/httpx deprecation warning appears in test evidence; it is not a failed
test. The original starter architecture and frontend are preserved.

## Lessons from the recorded run

Worktrees kept each agent's edits and commits separate while both tasks ran.
They did not remove the need to inspect shared-file changes and test the result
after merging. An independent critic improved the API documentation even when
the feature already passed its tests. A later revision made the example and
response-preservation evidence stronger without inventing a new bug.

This is an agent-assisted report of actual work. The student should confirm and
personalize the reflection before submitting it as personal learning.
