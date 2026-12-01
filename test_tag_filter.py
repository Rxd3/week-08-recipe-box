"""Exact, case-sensitive tag filtering through the public recipe API."""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def add_recipe(title, tags, ingredients=None):
    response = client.post(
        "/recipes",
        json={"title": title, "tags": tags, "ingredients": ingredients or []},
    )
    assert response.status_code == 200
    return response.json()


def test_tag_filter_matches_whole_tags_and_preserves_order_and_shape():
    first = add_recipe(
        "Toast", ["quick", "breakfast"], ["2 slices bread", "10 g butter"]
    )
    add_recipe("Brunch", ["late-breakfast"])
    add_recipe("Breakfast bowl", ["breakfast-time"])
    second = add_recipe("Pancakes", ["breakfast", "sweet"])
    add_recipe("Untagged", [])

    response = client.get("/recipes", params={"tag": "breakfast"})

    assert response.status_code == 200
    assert response.json() == [first, second]


@pytest.mark.parametrize("tag", ["Breakfast", "BREAKFAST", "breakfast"])
def test_tag_filter_is_case_sensitive(tag):
    recipes = {
        value: add_recipe(value, [value])
        for value in ["Breakfast", "BREAKFAST", "breakfast"]
    }
    assert client.get("/recipes", params={"tag": tag}).json() == [recipes[tag]]


def test_unknown_tag_returns_empty_list():
    add_recipe("Toast", ["breakfast"])
    response = client.get("/recipes", params={"tag": "dinner"})
    assert response.status_code == 200
    assert response.json() == []


def test_omitting_tag_keeps_all_recipes_in_id_order():
    expected = [add_recipe("Toast", ["breakfast"]), add_recipe("Soup", [])]
    response = client.get("/recipes")
    assert response.status_code == 200
    assert response.json() == expected


def test_empty_tag_matches_only_explicit_empty_tag():
    add_recipe("Toast", ["breakfast"])
    add_recipe("Untagged", [])
    empty = add_recipe("Empty tag", [""])
    response = client.get("/recipes", params={"tag": ""})
    assert response.status_code == 200
    assert response.json() == [empty]


def test_sql_like_input_is_treated_as_literal_tag():
    tag = "' OR 1=1 --"
    add_recipe("Toast", ["breakfast"])
    literal = add_recipe("Literal tag", [tag])
    response = client.get("/recipes", params={"tag": tag})
    assert response.status_code == 200
    assert response.json() == [literal]
    assert len(client.get("/recipes").json()) == 2
