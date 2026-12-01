# Starter — Recipe Box

A tiny FastAPI + SQLite service with a static frontend. Your playground for concurrent
agents and a generator–critic loop.

## Setup
```bash
pip install -r requirements.txt
pytest                      # run the test suite
uvicorn main:app --reload   # http://localhost:8000  (UI at /, docs at /docs)
```

## Endpoints
- `POST /recipes` `{ "title": ..., "ingredients": [...], "tags": [...] }`
- `GET /recipes`, `GET /recipes/{id}`
- `GET /shopping-list?ids=1,2,3` (exact ingredient deduplication; see [contract](docs/shopping-list.md))

`GET /recipes?tag=breakfast` returns recipes containing the exact tag `breakfast`.
Matching is case-sensitive and checks the whole tag: `Breakfast` and
`late-breakfast` do not match `breakfast`. Omitting `tag` returns all recipes;
`?tag=` matches only an explicitly stored empty-string tag. No matches returns
`[]`. Both filtered and unfiltered lists retain the complete recipe objects
(`id`, `title`, `ingredients`, and `tags`) in ascending `id` order.

With the app running at `http://localhost:8000`, run this PowerShell example to
create a recipe and retrieve breakfast recipes with their ingredients:

```powershell
$recipeBody = @{
    title = "Toast"
    ingredients = @("2 slices bread", "10 g butter")
    tags = @("quick", "breakfast")
} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/recipes" -Method Post `
    -ContentType "application/json" -Body $recipeBody
Invoke-RestMethod -Uri "http://localhost:8000/recipes?tag=breakfast" |
    ConvertTo-Json -Depth 5
```

The filtered response includes the new Toast recipe with both ingredients.
Preexisting recipes with the `breakfast` tag may also be returned. Each run
creates a new recipe.

Filtering currently loads and decodes every recipe before checking its tags, so
each request takes O(all stored recipe data) work. This keeps the tiny starter
portable across SQLite installations without requiring JSON extensions. For a
larger recipe collection or higher request volume, consider database-side
filtering or normalized tags with an index.

## Parallel work with git worktrees
```bash
git worktree add ../recipe-task-a -b task-a
git worktree add ../recipe-task-b -b task-b
```

## Files
- `main.py` — the app
- `static/index.html` — minimal UI
- `test_main.py` — pytest suite
- `docs/TASKS.md` — independent tasks (safe to run in parallel)
