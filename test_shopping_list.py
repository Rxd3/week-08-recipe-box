"""Shopping lists preserve recipe order and exact ingredient text."""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def create_recipe(title, ingredients):
    response = client.post(
        "/recipes", json={"title": title, "ingredients": ingredients}
    )
    assert response.status_code == 200
    return response.json()["id"]


def test_merges_recipes_in_requested_order_and_deduplicates():
    first = create_recipe("First", ["flour", "milk", "flour"])
    second = create_recipe("Second", ["milk", "eggs", "salt", "eggs"])

    response = client.get(f"/shopping-list?ids={second},{first},{second}")

    assert response.status_code == 200
    assert response.json() == {"ingredients": ["milk", "eggs", "salt", "flour"]}


def test_preserves_exact_strings_including_case_whitespace_and_quantities():
    first = create_recipe("First", ["200 g flour", "Milk", " milk ", "", "milk"])
    second = create_recipe("Second", ["100 g flour", "Milk", "", " milk "])

    response = client.get(f"/shopping-list?ids={first},{second}")

    assert response.status_code == 200
    assert response.json() == {
        "ingredients": ["200 g flour", "Milk", " milk ", "", "milk", "100 g flour"]
    }


def test_whitespace_and_leading_zero_ids_are_accepted():
    recipe_id = create_recipe("Soup", ["water"])
    response = client.get(
        "/shopping-list", params={"ids": f" 00{recipe_id} , {recipe_id} "}
    )
    assert response.status_code == 200
    assert response.json() == {"ingredients": ["water"]}


@pytest.mark.parametrize("ids", [None, "", "   "])
def test_empty_selection(ids):
    create_recipe("Unselected", ["water"])
    response = client.get("/shopping-list", params={} if ids is None else {"ids": ids})
    assert response.status_code == 200
    assert response.json() == {"ingredients": []}


def test_recipe_without_ingredients():
    recipe_id = create_recipe("Empty", [])
    response = client.get(f"/shopping-list?ids={recipe_id}")
    assert response.status_code == 200
    assert response.json() == {"ingredients": []}


def test_unknown_recipes_return_all_missing_ids_without_partial_result():
    recipe_id = create_recipe("Known", ["water"])
    response = client.get(f"/shopping-list?ids=999,{recipe_id},998,999")
    assert response.status_code == 404
    assert response.json() == {"detail": {"missing_recipe_ids": [999, 998]}}


@pytest.mark.parametrize(
    "ids",
    [
        "0",
        "-1",
        "+1",
        "1.0",
        "abc",
        "1,,2",
        ",1",
        "1,",
        "1, ,2",
        "1;DROP TABLE recipes",
        "9223372036854775808",
        "9" * 5000,
        "١",
        "1,0",
    ],
)
def test_invalid_ids_return_validation_error(ids):
    response = client.get("/shopping-list", params={"ids": ids})
    assert response.status_code == 422


def test_largest_sqlite_integer_is_a_valid_but_missing_id():
    response = client.get("/shopping-list?ids=9223372036854775807")
    assert response.status_code == 404
    assert response.json() == {"detail": {"missing_recipe_ids": [9223372036854775807]}}
