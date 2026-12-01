# Shopping list

`GET /shopping-list?ids=1,2,3` returns `{"ingredients": ["flour", "milk"]}`.

- IDs are comma-separated positive decimal SQLite integers. Whitespace around
  each ID and leading zeros are allowed. Duplicate IDs are ignored.
- Missing `ids`, an empty value, or whitespace alone selects no recipes and
  returns `{"ingredients": []}`. Empty entries within a nonempty list are invalid.
- Malformed, zero, negative, and out-of-range IDs return HTTP 422.
- Unknown recipes return HTTP 404 with
  `{"detail": {"missing_recipe_ids": [3]}}`; no partial list is returned.
- Ingredients follow requested recipe order, then each recipe's ingredient order.
  Exact duplicate strings are removed, including duplicates within one recipe.
  Case, whitespace, quantities, units, and empty ingredient strings are preserved.
  Quantities are not summed and different ingredient strings are not combined.

The endpoint reads recipes without changing their ingredients or tags. Tests use
the existing autouse temporary-database fixture in `conftest.py`.
