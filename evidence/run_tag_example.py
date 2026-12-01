"""Replay the README example against TestClient with an isolated temporary DB."""

import datetime
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
import main


def run():
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    payload = {
        "title": "Toast",
        "ingredients": ["2 slices bread", "10 g butter"],
        "tags": ["quick", "breakfast"],
    }
    original_database = main.DB_PATH
    with tempfile.TemporaryDirectory(prefix="recipe-tag-example-") as directory:
        main.DB_PATH = Path(directory) / "example.db"
        try:
            main.init_db()
            with TestClient(main.app) as client:
                created = client.post("/recipes", json=payload)
                filtered = client.get("/recipes", params={"tag": "breakfast"})
            assert created.status_code == 200
            assert filtered.status_code == 200
            assert filtered.json() == [created.json()]
            assert filtered.json()[0]["ingredients"] == payload["ingredients"]
        finally:
            main.DB_PATH = original_database

    record = {
        "started_utc": started,
        "finished_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "transport": "FastAPI TestClient; isolated temporary SQLite database",
        "requests": [
            {
                "method": "POST",
                "path": "/recipes",
                "json": payload,
                "status": created.status_code,
                "response": created.json(),
            },
            {
                "method": "GET",
                "path": "/recipes?tag=breakfast",
                "status": filtered.status_code,
                "response": filtered.json(),
            },
        ],
    }
    destination = Path(__file__).with_name("generator-round-2-api.json")
    destination.write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    run()
