"""Flask routes and form parsing for the diet planner app."""

from __future__ import annotations

from copy import deepcopy
from io import BytesIO

from flask import Flask, redirect, render_template, request, send_file, url_for

from planner_data import (
    PROFILE_CALORIES,
    RESTRICTION_OPTIONS,
    delete_meal,
    get_meals_by_category,
    load_meal_library,
    normalize_tags,
    upsert_meal,
)
from planner_service import (
    PersonPlanRequest,
    PlanRequest,
    build_four_week_plan,
    build_plan_pdf,
)


app = Flask(__name__)


def get_restrictions_from_form(form=None) -> list[str]:
    """Return normalized dietary restrictions from a submitted form."""
    if form is None:
        return []
    return normalize_tags(form.getlist("restrictions"))


def get_meal_context(restrictions: list[str] | None = None) -> dict:
    """Load meals grouped by category for the planner UI."""
    grouped = get_meals_by_category(restrictions)
    return {
        "breakfasts": grouped["breakfast"],
        "lunches": grouped["lunch"],
        "dinners": grouped["dinner"],
    }


def get_available_names(restrictions: list[str] | None = None) -> dict[str, set[str]]:
    """Return the selectable meal names for each category."""
    context = get_meal_context(restrictions)
    return {
        "breakfasts": {meal["name"] for meal in context["breakfasts"]},
        "lunches": {meal["name"] for meal in context["lunches"]},
        "dinners": {meal["name"] for meal in context["dinners"]},
    }


def serialize_people_for_form(people: list[PersonPlanRequest]) -> list[dict[str, str]]:
    """Convert normalized people into string values for form rendering."""
    return [
        {"name": person.name, "daily_calories": str(person.daily_calories)}
        for person in people
    ]


def get_people_state_from_form(form) -> list[dict[str, str]]:
    """Preserve the raw person rows from form input for re-rendering."""
    names = form.getlist("person_names")
    calories = form.getlist("person_calories")
    count = max(len(names), len(calories), 1)
    people = []
    for person_index in range(count):
        people.append(
            {
                "name": names[person_index].strip() if person_index < len(names) else "",
                "daily_calories": (
                    calories[person_index].strip()
                    if person_index < len(calories)
                    else ""
                ),
            }
        )
    return people


def parse_people_form(form) -> tuple[list[PersonPlanRequest] | None, str | None]:
    """Validate and normalize the person rows from the planner form."""
    people: list[PersonPlanRequest] = []
    names = form.getlist("person_names")
    calories = form.getlist("person_calories")
    count = max(len(names), len(calories), 1)

    for person_index in range(count):
        raw_name = names[person_index].strip() if person_index < len(names) else ""
        raw_calories = calories[person_index].strip() if person_index < len(calories) else ""
        if not raw_name and not raw_calories:
            continue
        if not raw_calories:
            return None, f"Enter calories for person {person_index + 1}."
        try:
            daily_calories = int(raw_calories)
        except ValueError:
            return None, (
                f"Calories for person {person_index + 1} must be a whole number."
            )
        if daily_calories < 1200 or daily_calories > 4500:
            return None, (
                f"Choose calories between 1200 and 4500 for person {person_index + 1}."
            )
        people.append(
            PersonPlanRequest(
                name=raw_name or f"Person {len(people) + 1}",
                daily_calories=daily_calories,
            )
        )

    if not people:
        return None, "Add at least one person to the plan."
    return people, None


def render_index(form_state, error=None, plan=None, status_code=200):
    """Render the main planner page with the current form and plan state."""
    context = get_meal_context()
    return (
        render_template(
            "index.html",
            breakfasts=context["breakfasts"],
            lunches=context["lunches"],
            dinners=context["dinners"],
            form_state=form_state,
            restriction_options=RESTRICTION_OPTIONS,
            error=error,
            plan=plan,
        ),
        status_code,
    )


def parse_form(form) -> tuple[PlanRequest | None, str | None]:
    """Validate a planner form submission and build a plan request."""
    people, people_error = parse_people_form(form)
    if people_error or people is None:
        return None, people_error

    restrictions = get_restrictions_from_form(form)
    breakfasts = form.getlist("breakfasts")
    lunches = form.getlist("lunches")
    dinners = form.getlist("dinners")
    if not breakfasts or not lunches or not dinners:
        return None, "Select at least one breakfast, one lunch, and one dinner."

    available_names = get_available_names(restrictions)
    if not set(breakfasts).issubset(available_names["breakfasts"]):
        return None, "One of the selected breakfasts no longer exists. Refresh and try again."
    if not set(lunches).issubset(available_names["lunches"]):
        return None, "One of the selected lunches no longer exists. Refresh and try again."
    if not set(dinners).issubset(available_names["dinners"]):
        return None, "One of the selected dinners no longer exists. Refresh and try again."

    return PlanRequest(people=people, breakfasts=breakfasts, lunches=lunches, dinners=dinners), None


def get_form_state(form=None, people: list[PersonPlanRequest] | None = None):
    """Build the form state used to render the planner UI."""
    restrictions = get_restrictions_from_form(form)
    context = get_meal_context(restrictions)
    if form is None:
        return {
            "people": [{"name": "Person 1", "daily_calories": "2200"}],
            "restrictions": [],
            "breakfasts": [meal["name"] for meal in context["breakfasts"][:4]],
            "lunches": [meal["name"] for meal in context["lunches"][:5]],
            "dinners": [meal["name"] for meal in context["dinners"][:5]],
        }
    return {
        "people": (
            serialize_people_for_form(people)
            if people is not None
            else get_people_state_from_form(form)
        ),
        "restrictions": restrictions,
        "breakfasts": form.getlist("breakfasts"),
        "lunches": form.getlist("lunches"),
        "dinners": form.getlist("dinners"),
    }


@app.get("/")
def index():
    """Render the planner home page."""
    return render_index(get_form_state())[0]


@app.post("/plan")
def plan_preview():
    """Render the browser preview for a submitted meal plan."""
    plan_request, error = parse_form(request.form)
    form_state = (
        get_form_state(request.form, people=plan_request.people)
        if plan_request is not None
        else get_form_state(request.form)
    )
    if error or plan_request is None:
        return render_index(form_state, error=error, status_code=400)
    plan = build_four_week_plan(plan_request)
    return render_index(form_state, plan=plan)[0]


@app.post("/download")
def download_plan():
    """Generate and return the printable PDF for a submitted plan."""
    plan_request, error = parse_form(request.form)
    if error or plan_request is None:
        return render_index(get_form_state(request.form), error=error, status_code=400)
    plan = build_four_week_plan(plan_request)
    pdf_bytes = build_plan_pdf(plan)
    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="4-week-meal-plan.pdf",
    )


def format_components_for_editor(meal: dict) -> dict:
    """Add textarea-friendly component lines to a meal for editor rendering."""
    meal_copy = deepcopy(meal)
    meal_copy["component_lines"] = {
        profile: "\n".join(
            f"{component['name']}|{component['quantity']}|{component['unit']}"
            for component in meal_copy["profiles"][profile]["components"]
        )
        for profile in PROFILE_CALORIES
    }
    return meal_copy


def get_editor_draft() -> dict:
    """Return the default blank meal editor draft."""
    return {
        "name": "",
        "category": "breakfast",
        "suitable_for": [],
        "profiles": {profile: {"calories": "", "components": []} for profile in PROFILE_CALORIES},
        "component_lines": {profile: "" for profile in PROFILE_CALORIES},
    }


def parse_components(text: str) -> tuple[list[dict] | None, str | None]:
    """Parse editor component rows into normalized component dictionaries."""
    components = []
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        parts = [part.strip() for part in line.split("|")]
        if len(parts) != 3:
            return None, f"Component line {line_number} must use Ingredient|Quantity|Unit."
        try:
            quantity = float(parts[1])
        except ValueError:
            return None, f"Component quantity on line {line_number} must be a number."
        components.append({"name": parts[0], "quantity": quantity, "unit": parts[2]})
    if not components:
        return None, "Each calorie profile needs at least one component."
    return components, None


def parse_editor_form(form) -> tuple[dict | None, str | None]:
    """Validate and normalize a meal editor submission."""
    name = form.get("name", "").strip()
    category = form.get("category", "").strip()
    suitable_for = normalize_tags(form.getlist("suitable_for"))
    if not name:
        return None, "Meal name is required."
    if category not in {"breakfast", "lunch", "dinner"}:
        return None, "Choose a valid meal category."

    profiles = {}
    for profile in PROFILE_CALORIES:
        calories_raw = form.get(f"profile_calories_{profile}", "").strip()
        if not calories_raw:
            return None, f"Enter calories for the {profile} profile."
        try:
            calories = int(calories_raw)
        except ValueError:
            return None, (
                f"Calories for the {profile} profile must be a whole number."
            )

        components, component_error = parse_components(form.get(f"components_{profile}", ""))
        if component_error:
            return None, f"{profile} profile: {component_error}"
        profiles[profile] = {"calories": calories, "components": components}

    return {
        "name": name,
        "category": category,
        "suitable_for": suitable_for,
        "profiles": profiles,
    }, None


def build_editor_context(error=None, message=None, draft=None):
    """Build the template context for the meal editor page."""
    grouped = get_meal_context()
    formatted_groups = {
        category: [format_components_for_editor(meal) for meal in meals]
        for category, meals in grouped.items()
    }
    return {
        "meals_by_category": formatted_groups,
        "profile_calories": PROFILE_CALORIES,
        "restriction_options": RESTRICTION_OPTIONS,
        "error": error,
        "message": message,
        "draft": draft or get_editor_draft(),
    }


@app.get("/meals")
def meal_editor():
    """Render the meal editor page."""
    message = "Meal saved." if request.args.get("saved") == "1" else None
    if request.args.get("deleted") == "1":
        message = "Meal deleted."
    return render_template("meals.html", **build_editor_context(message=message))


@app.post("/meals")
def save_meal_editor():
    """Handle create, update, and delete actions from the meal editor."""
    action = request.form.get("action", "add")
    original_name = request.form.get("original_name", "").strip() or None

    if action == "delete":
        if not original_name:
            return (
                render_template(
                    "meals.html",
                    **build_editor_context(error="Choose a meal to delete."),
                ),
                400,
            )
        delete_meal(original_name)
        return redirect(url_for("meal_editor", deleted=1))

    meal, error = parse_editor_form(request.form)
    draft = get_editor_draft() if meal is None else format_components_for_editor(meal)
    if error or meal is None:
        return (
            render_template(
                "meals.html",
                **build_editor_context(error=error, draft=draft),
            ),
            400,
        )

    existing_names = {entry["name"] for entry in load_meal_library()}
    if action == "add" and meal["name"] in existing_names:
        return (
            render_template(
                "meals.html",
                **build_editor_context(
                    error="A meal with that name already exists.",
                    draft=draft,
                ),
            ),
            400,
        )
    if action == "update" and meal["name"] != original_name and meal["name"] in existing_names:
        return (
            render_template(
                "meals.html",
                **build_editor_context(
                    error="Rename would conflict with an existing meal.",
                    draft=draft,
                ),
            ),
            400,
        )

    upsert_meal(meal, original_name=original_name if action == "update" else None)
    return redirect(url_for("meal_editor", saved=1))


if __name__ == "__main__":
    app.run(debug=True)
