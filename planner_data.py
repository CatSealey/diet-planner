"""Meal library loading, normalization, and persistence helpers."""

from __future__ import annotations

import json
from pathlib import Path


PROFILE_CALORIES = [1500, 2200, 2500]
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MEAL_SPLIT_RATIOS = {"breakfast": 0.20, "lunch": 0.34, "dinner": 0.35, "snack": 0.11}
RESTRICTION_OPTIONS = [
    "gluten-free",
    "dairy-free",
    "egg-free",
    "nut-free",
    "soy-free",
    "fish-free",
    "shellfish-free",
    "vegetarian",
    "vegan",
]
DATA_FILE = Path(__file__).resolve().with_name("meal_data.json")
BUNDLED_DATA_FILE = Path(__file__).resolve().with_name("starter_meals.json")


def normalize_tags(values: list[str] | None) -> list[str]:
    """Normalize dietary tags to a unique lowercase list."""
    if not values:
        return []
    seen: list[str] = []
    for value in values:
        tag = str(value).strip().lower()
        if tag and tag not in seen:
            seen.append(tag)
    return seen


def normalize_meal(meal: dict) -> dict:
    """Normalize meal data loaded from disk or form input."""
    profiles = {}
    for profile_key, profile in meal["profiles"].items():
        calorie_key = int(profile_key)
        profiles[calorie_key] = {
            "calories": int(profile["calories"]),
            "components": [
                {
                    "name": str(component["name"]).strip(),
                    "quantity": float(component["quantity"]),
                    "unit": str(component["unit"]).strip(),
                }
                for component in profile["components"]
            ],
        }

    return {
        "name": str(meal["name"]).strip(),
        "category": str(meal["category"]).strip(),
        "suitable_for": normalize_tags(meal.get("suitable_for")),
        "profiles": {profile: profiles[profile] for profile in PROFILE_CALORIES},
    }


def serialize_meal(meal: dict) -> dict:
    """Convert a normalized meal into the JSON storage shape."""
    normalized = normalize_meal(meal)
    return {
        "name": normalized["name"],
        "category": normalized["category"],
        "suitable_for": normalized["suitable_for"],
        "profiles": {
            str(profile): {
                "calories": details["calories"],
                "components": details["components"],
            }
            for profile, details in normalized["profiles"].items()
        },
    }


def load_bundled_meal_library() -> list[dict]:
    """Load and normalize the bundled starter meal library."""
    meals = json.loads(BUNDLED_DATA_FILE.read_text(encoding="utf-8"))
    return [normalize_meal(meal) for meal in meals]


def merge_bundled_meals(
    stored_meals: list[dict],
    bundled_meals: list[dict],
) -> tuple[list[dict], bool]:
    """Merge bundled starter meals into stored data without overwriting edits."""
    changed = False
    bundled_lookup = {meal["name"]: meal for meal in bundled_meals}
    merged: list[dict] = []

    for meal in stored_meals:
        normalized = normalize_meal(meal)
        bundled = bundled_lookup.get(normalized["name"])
        if bundled and not normalized["suitable_for"] and bundled["suitable_for"]:
            normalized["suitable_for"] = bundled["suitable_for"]
            changed = True
        merged.append(normalized)

    existing_names = {meal["name"] for meal in merged}
    for bundled in bundled_meals:
        if bundled["name"] not in existing_names:
            merged.append(bundled)
            changed = True

    return merged, changed


def save_meal_library(meals: list[dict]) -> None:
    """Persist the meal library to the editable JSON store."""
    serialized = [serialize_meal(meal) for meal in meals]
    DATA_FILE.write_text(json.dumps(serialized, indent=2), encoding="utf-8")


def ensure_data_file() -> None:
    """Create the editable meal data file on first run."""
    if DATA_FILE.exists():
        return
    save_meal_library(load_bundled_meal_library())


def load_meal_library() -> list[dict]:
    """Load the editable meal library, merging in new bundled meals."""
    ensure_data_file()
    stored_meals = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    normalized_stored = [normalize_meal(meal) for meal in stored_meals]
    merged, changed = merge_bundled_meals(normalized_stored, load_bundled_meal_library())
    if changed:
        save_meal_library(merged)
    return merged


def get_meals_by_name() -> dict[str, dict]:
    """Return the meal library keyed by meal name."""
    return {meal["name"]: meal for meal in load_meal_library()}


def meal_matches_restrictions(meal: dict, restrictions: list[str] | None = None) -> bool:
    """Return whether a meal satisfies every requested dietary restriction."""
    required = set(normalize_tags(restrictions))
    if not required:
        return True
    return required.issubset(set(meal.get("suitable_for", [])))


def get_meals_by_category(restrictions: list[str] | None = None) -> dict[str, list[dict]]:
    """Return meals grouped by category, optionally filtered by restrictions."""
    categories = {"breakfast": [], "lunch": [], "dinner": []}
    for meal in load_meal_library():
        if meal_matches_restrictions(meal, restrictions):
            categories[meal["category"]].append(meal)
    return categories


def upsert_meal(meal: dict, original_name: str | None = None) -> None:
    """Insert or update a meal in the editable library."""
    normalized = normalize_meal(meal)
    meals = load_meal_library()
    for index, existing in enumerate(meals):
        if existing["name"] == (original_name or normalized["name"]):
            meals[index] = normalized
            save_meal_library(meals)
            return
    meals.append(normalized)
    save_meal_library(meals)


def delete_meal(name: str) -> None:
    """Delete a meal from the editable library by name."""
    meals = [meal for meal in load_meal_library() if meal["name"] != name]
    save_meal_library(meals)
