"""Recipe Box — starter app for Week 8.

A tiny FastAPI service for recipes and tags, with a static frontend. Use it as the
playground for concurrent multi-agent work and a generator-critic loop.

Run:
    pip install -r requirements.txt
    uvicorn main:app --reload
    # open http://localhost:8000/
Test:
    pytest
"""

import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

BASE = Path(__file__).parent
DB_PATH = BASE / "recipes.db"

app = FastAPI(title="Recipe Box")


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(get_db()) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS recipes (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                ingredients TEXT NOT NULL,  -- JSON list of strings
                tags        TEXT NOT NULL   -- JSON list of strings
            )""")
        conn.commit()


init_db()


class RecipeIn(BaseModel):
    title: str
    ingredients: list[str] = []
    tags: list[str] = []


def _row_to_recipe(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": json.loads(row["ingredients"]),
        "tags": json.loads(row["tags"]),
    }


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")


@app.post("/recipes")
def create_recipe(recipe: RecipeIn):
    with closing(get_db()) as conn:
        cur = conn.execute(
            "INSERT INTO recipes (title, ingredients, tags) VALUES (?, ?, ?)",
            (recipe.title, json.dumps(recipe.ingredients), json.dumps(recipe.tags)),
        )
        conn.commit()
        rid = cur.lastrowid
    return {"id": rid, **recipe.model_dump()}


@app.get("/recipes")
def list_recipes(tag: str | None = None):
    """List recipes in creation order, optionally matching an exact tag."""
    with closing(get_db()) as conn:
        rows = conn.execute("SELECT * FROM recipes ORDER BY id").fetchall()
    recipes = [_row_to_recipe(r) for r in rows]
    if tag is not None:
        recipes = [recipe for recipe in recipes if tag in recipe["tags"]]
    return recipes


@app.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: int):
    with closing(get_db()) as conn:
        row = conn.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="unknown recipe")
    return _row_to_recipe(row)


@app.get("/shopping-list")
def shopping_list(ids: str = ""):
    """Collect exact ingredient strings in their first requested occurrence order."""
    recipe_ids = []
    for value in ids.split(",") if ids.strip() else []:
        value = value.strip()
        if not re.fullmatch(r"[0-9]+", value):
            raise HTTPException(status_code=422, detail="ids must be positive integers")
        # Bound conversion before int() to handle arbitrarily long user input.
        normalized = value.lstrip("0")
        if not normalized or len(normalized) > 19:
            raise HTTPException(status_code=422, detail="ids must be positive integers")
        recipe_id = int(normalized)
        if recipe_id > 9223372036854775807:
            raise HTTPException(
                status_code=422, detail="ids exceed SQLite integer range"
            )
        if recipe_id not in recipe_ids:
            recipe_ids.append(recipe_id)

    ingredients = []
    seen = set()
    missing = []
    with closing(get_db()) as conn:
        for recipe_id in recipe_ids:
            row = conn.execute(
                "SELECT ingredients FROM recipes WHERE id = ?", (recipe_id,)
            ).fetchone()
            if row is None:
                missing.append(recipe_id)
                continue
            for ingredient in json.loads(row["ingredients"]):
                if ingredient not in seen:
                    seen.add(ingredient)
                    ingredients.append(ingredient)
    if missing:
        raise HTTPException(status_code=404, detail={"missing_recipe_ids": missing})
    return {"ingredients": ingredients}
