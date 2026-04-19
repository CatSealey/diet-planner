"""Meal plan scaling, schedule generation, and PDF rendering."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from planner_data import DAY_NAMES, MEAL_SPLIT_RATIOS, PROFILE_CALORIES, get_meals_by_name


@dataclass(frozen=True)
class PersonPlanRequest:
    """Normalized planner input for one person in the household."""

    name: str
    daily_calories: int


@dataclass(frozen=True)
class PlanRequest:
    """Normalized planner input for the full household meal plan."""

    people: list[PersonPlanRequest]
    breakfasts: list[str]
    lunches: list[str]
    dinners: list[str]


def clamp(value: float, lower: float, upper: float) -> float:
    """Clamp a numeric value between lower and upper bounds."""
    return max(lower, min(value, upper))


def interpolate_value(
    value: float,
    lower_key: int,
    upper_key: int,
    lower_value: float,
    upper_value: float,
) -> float:
    """Linearly interpolate a value between two calorie anchors."""
    if lower_key == upper_key:
        return lower_value
    ratio = (value - lower_key) / (upper_key - lower_key)
    return lower_value + ((upper_value - lower_value) * ratio)


def get_anchor_profiles(daily_calories: int) -> tuple[int, int]:
    """Return the two profile anchors surrounding a calorie target."""
    bounded = int(clamp(daily_calories, PROFILE_CALORIES[0], PROFILE_CALORIES[-1]))
    for lower, upper in zip(PROFILE_CALORIES, PROFILE_CALORIES[1:]):
        if lower <= bounded <= upper:
            return lower, upper
    return PROFILE_CALORIES[-1], PROFILE_CALORIES[-1]


def format_quantity(quantity: float, unit: str) -> str:
    """Format quantities for readable portion and shopping list output."""
    if unit in {"biscuits", "wraps", "fruit", "pieces"}:
        rounded = round(quantity * 2) / 2
        if float(rounded).is_integer():
            return f"{int(rounded)} {unit}"
        return f"{rounded:.1f} {unit}"
    if quantity >= 100:
        rounded = round(quantity)
        return f"{rounded} {unit}"
    rounded = round(quantity, 1)
    if float(rounded).is_integer():
        return f"{int(rounded)} {unit}"
    return f"{rounded:.1f} {unit}"


def scale_meal(
    meal_name: str,
    daily_calories: int,
    meal_lookup: dict[str, dict] | None = None,
) -> dict[str, Any]:
    """Scale one meal to the requested calorie target."""
    lookup = meal_lookup or get_meals_by_name()
    meal = lookup[meal_name]
    lower_key, upper_key = get_anchor_profiles(daily_calories)
    lower_profile = meal["profiles"][lower_key]
    upper_profile = meal["profiles"][upper_key]
    bounded_calories = clamp(daily_calories, PROFILE_CALORIES[0], PROFILE_CALORIES[-1])

    components = []
    for lower_component, upper_component in zip(
        lower_profile["components"],
        upper_profile["components"],
    ):
        quantity = interpolate_value(
            bounded_calories,
            lower_key,
            upper_key,
            lower_component["quantity"],
            upper_component["quantity"],
        )
        components.append(
            {
                "name": lower_component["name"],
                "quantity": quantity,
                "unit": lower_component["unit"],
                "display": format_quantity(quantity, lower_component["unit"]),
            }
        )

    calories = round(
        interpolate_value(
            bounded_calories,
            lower_key,
            upper_key,
            lower_profile["calories"],
            upper_profile["calories"],
        )
    )
    return {
        "name": meal_name,
        "category": meal["category"],
        "suitable_for": meal.get("suitable_for", []),
        "calories": calories,
        "components": components,
    }


def get_daily_targets(daily_calories: int) -> dict[str, int]:
    """Split daily calories into breakfast, lunch, dinner, and snack targets."""
    breakfast = round(daily_calories * MEAL_SPLIT_RATIOS["breakfast"])
    lunch = round(daily_calories * MEAL_SPLIT_RATIOS["lunch"])
    dinner = round(daily_calories * MEAL_SPLIT_RATIOS["dinner"])
    snack = daily_calories - breakfast - lunch - dinner
    return {
        "breakfast": breakfast,
        "lunch": lunch,
        "dinner": dinner,
        "snack": snack,
    }


def get_snack_plan(daily_calories: int) -> dict[str, Any]:
    """Return the auto-generated snack plan for a calorie target."""
    if daily_calories <= 1800:
        components = [
            {"name": "Fruit", "quantity": 1, "unit": "fruit", "display": "1 fruit"},
            {"name": "Clear Whey", "quantity": 1, "unit": "servings", "display": "1 serving"},
        ]
    else:
        components = [
            {"name": "Fruit", "quantity": 2, "unit": "fruit", "display": "2 fruit"},
            {"name": "Clear Whey", "quantity": 1, "unit": "servings", "display": "1 serving"},
        ]
    return {
        "name": "Daily snack",
        "category": "snack",
        "calories": get_daily_targets(daily_calories)["snack"],
        "components": components,
    }


def rotate_pick(options: list[str], index: int) -> str:
    """Pick an item from a rotating list using modulo indexing."""
    return options[index % len(options)]


def rotate_pair(options: list[str], week_index: int) -> tuple[str, str]:
    """Return the two rotating meals used within one week block."""
    first = rotate_pick(options, week_index * 2)
    second = rotate_pick(options, (week_index * 2) + 1)
    return first, second


def add_to_shopping_list(
    shopping: defaultdict[tuple[str, str], float],
    meal: dict[str, Any],
    multiplier: int = 1,
) -> None:
    """Accumulate a meal's components into the shopping list totals."""
    for component in meal["components"]:
        shopping[(component["name"], component["unit"])] += component["quantity"] * multiplier


def build_shopping_list(items: defaultdict[tuple[str, str], float]) -> list[str]:
    """Convert shopping list totals into printable lines."""
    lines = []
    for (name, unit), quantity in sorted(items.items()):
        lines.append(f"{format_quantity(quantity, unit)} {name.lower()}")
    return lines


def aggregate_components(meals: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Combine repeated components across several meal portions."""
    totals: defaultdict[tuple[str, str], float] = defaultdict(float)
    for meal in meals:
        for component in meal["components"]:
            totals[(component["name"], component["unit"])] += component["quantity"]
    return [
        {
            "name": name,
            "unit": unit,
            "quantity": quantity,
            "display": format_quantity(quantity, unit),
        }
        for (name, unit), quantity in sorted(totals.items())
    ]


def aggregate_portions(meals: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate several portions of the same meal into one household total."""
    first = meals[0]
    return {
        "name": first["name"],
        "category": first["category"],
        "suitable_for": first.get("suitable_for", []),
        "calories": sum(meal["calories"] for meal in meals),
        "components": aggregate_components(meals),
    }


def build_group_summary(
    meal_names: list[str],
    people: list[PersonPlanRequest],
    meal_lookup: dict[str, dict],
) -> list[dict[str, Any]]:
    """Build per-meal household and per-person portion summaries."""
    summary = []
    for meal_name in meal_names:
        person_portions = []
        for person in people:
            portion = scale_meal(meal_name, person.daily_calories, meal_lookup)
            person_portions.append(
                {
                    "person_name": person.name,
                    "daily_calories": person.daily_calories,
                    "portion": portion,
                }
            )
        summary.append(
            {
                "name": meal_name,
                "suitable_for": person_portions[0]["portion"].get("suitable_for", []),
                "household": aggregate_portions([entry["portion"] for entry in person_portions]),
                "people": person_portions,
            }
        )
    return summary


def get_household_daily_targets(people: list[PersonPlanRequest]) -> dict[str, int]:
    """Sum meal target splits across every person in the household."""
    totals = {"breakfast": 0, "lunch": 0, "dinner": 0, "snack": 0}
    for person in people:
        targets = get_daily_targets(person.daily_calories)
        for key in totals:
            totals[key] += targets[key]
    return totals


def build_portion_summary(plan_request: PlanRequest) -> dict[str, list[dict[str, Any]]]:
    """Build the Portion Guide data for the selected meal set."""
    meal_lookup = get_meals_by_name()
    return {
        "breakfasts": build_group_summary(
            plan_request.breakfasts,
            plan_request.people,
            meal_lookup,
        ),
        "lunches": build_group_summary(plan_request.lunches, plan_request.people, meal_lookup),
        "dinners": build_group_summary(plan_request.dinners, plan_request.people, meal_lookup),
        "snack": [
            {
                "name": "Daily snack",
                "suitable_for": [],
                "household": aggregate_portions(
                    [
                        get_snack_plan(person.daily_calories)
                        for person in plan_request.people
                    ]
                ),
                "people": [
                    {
                        "person_name": person.name,
                        "daily_calories": person.daily_calories,
                        "portion": get_snack_plan(person.daily_calories),
                    }
                    for person in plan_request.people
                ],
            }
        ],
    }


# pylint: disable=too-many-locals
def build_four_week_plan(plan_request: PlanRequest) -> dict[str, Any]:
    """Build the four-week schedule, portions, and shopping lists."""
    meal_lookup = get_meals_by_name()
    weeks = []
    for week_index in range(4):
        breakfast_rows = [
            rotate_pick(plan_request.breakfasts, (week_index * 7) + day_index)
            for day_index in range(7)
        ]
        lunch_a, lunch_b = rotate_pair(plan_request.lunches, week_index)
        dinner_a, dinner_b = rotate_pair(plan_request.dinners, week_index)
        shopping: defaultdict[tuple[str, str], float] = defaultdict(float)
        schedule = []

        for day_index, day_name in enumerate(DAY_NAMES):
            lunch_name = lunch_a if day_index < 3 else lunch_b
            dinner_name = dinner_a if day_index < 3 else dinner_b
            breakfast_name = breakfast_rows[day_index]
            schedule.append(
                {
                    "day": day_name,
                    "breakfast": breakfast_name,
                    "lunch": lunch_name,
                    "dinner": dinner_name,
                }
            )
            for person in plan_request.people:
                add_to_shopping_list(
                    shopping,
                    scale_meal(breakfast_name, person.daily_calories, meal_lookup),
                )
                add_to_shopping_list(
                    shopping,
                    scale_meal(lunch_name, person.daily_calories, meal_lookup),
                )
                add_to_shopping_list(
                    shopping,
                    scale_meal(dinner_name, person.daily_calories, meal_lookup),
                )
                add_to_shopping_list(shopping, get_snack_plan(person.daily_calories))

        weeks.append(
            {
                "number": week_index + 1,
                "schedule": schedule,
                "shopping_list": build_shopping_list(shopping),
            }
        )

    return {
        "people": [
            {
                "name": person.name,
                "daily_calories": person.daily_calories,
                "daily_targets": get_daily_targets(person.daily_calories),
            }
            for person in plan_request.people
        ],
        "household_daily_calories": sum(person.daily_calories for person in plan_request.people),
        "daily_targets": get_household_daily_targets(plan_request.people),
        "portion_summary": build_portion_summary(plan_request),
        "weeks": weeks,
    }


def create_pdf_styles() -> dict[str, ParagraphStyle]:
    """Create the ReportLab paragraph styles used in the PDF output."""
    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        "MealPlannerBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=12,
        spaceAfter=4,
    )
    heading = ParagraphStyle(
        "MealPlannerHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#14342b"),
        spaceBefore=8,
        spaceAfter=5,
    )
    subheading = ParagraphStyle(
        "MealPlannerSubheading",
        parent=styles["Heading3"],
        textColor=colors.HexColor("#305a49"),
        spaceBefore=6,
        spaceAfter=4,
    )
    title = ParagraphStyle(
        "MealPlannerTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#10241d"),
        spaceAfter=8,
    )
    return {"body": body, "heading": heading, "subheading": subheading, "title": title}


def create_schedule_table(week: dict[str, Any]) -> Table:
    """Create the weekly schedule table used in the PDF output."""
    rows = [["Day", "Breakfast", "Lunch", "Dinner"]]
    for row in week["schedule"]:
        rows.append([row["day"], row["breakfast"], row["lunch"], row["dinner"]])
    table = Table(rows, colWidths=[24 * mm, 44 * mm, 55 * mm, 55 * mm], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dce7df")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#97ab9c")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7faf7")]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return table


# pylint: disable=too-many-locals
def build_plan_pdf(plan: dict[str, Any]) -> bytes:
    """Render the generated household plan into a printable PDF."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="4 Week Meal Plan",
    )
    styles = create_pdf_styles()
    story = []

    story.append(Paragraph("4-Week Meal Plan", styles["title"]))
    story.append(
        Paragraph(
            f"Household daily calories: {plan['household_daily_calories']} kcal",
            styles["body"],
        )
    )
    for person in plan["people"]:
        story.append(
            Paragraph(
                f"{person['name']}: {person['daily_calories']} kcal",
                styles["body"],
            )
        )
    targets = plan["daily_targets"]
    story.append(
        Paragraph(
            (
                "Household target split: "
                f"breakfast {targets['breakfast']} kcal, "
                f"lunch {targets['lunch']} kcal, "
                f"dinner {targets['dinner']} kcal, "
                f"snack {targets['snack']} kcal."
            ),
            styles["body"],
        )
    )
    story.append(Spacer(1, 6))

    meal_groups = (
        ("Breakfast options", plan["portion_summary"]["breakfasts"]),
        ("Lunch options", plan["portion_summary"]["lunches"]),
        ("Dinner options", plan["portion_summary"]["dinners"]),
        ("Snack", plan["portion_summary"]["snack"]),
    )
    for label, meals in meal_groups:
        story.append(Paragraph(label, styles["heading"]))
        for meal in meals:
            household = meal["household"]
            suitability = ""
            if meal.get("suitable_for"):
                suitability = f" Suitable for: {', '.join(meal['suitable_for'])}."
            components = ", ".join(
                component["display"] + " " + component["name"].lower()
                for component in household["components"]
            )
            story.append(
                Paragraph(
                    (
                        f"<b>{meal['name']}</b> household total "
                        f"({household['calories']} kcal): {components}.{suitability}"
                    ),
                    styles["body"],
                )
            )
            for person in meal["people"]:
                portion = person["portion"]
                person_components = ", ".join(
                    component["display"] + " " + component["name"].lower()
                    for component in portion["components"]
                )
                story.append(
                    Paragraph(
                        (
                            f"{person['person_name']} "
                            f"({person['daily_calories']} kcal): "
                            f"{person_components}."
                        ),
                        styles["body"],
                    )
                )
        story.append(Spacer(1, 4))

    story.append(PageBreak())

    for week in plan["weeks"]:
        story.append(Paragraph(f"Week {week['number']}", styles["heading"]))
        story.append(create_schedule_table(week))
        story.append(Spacer(1, 6))
        story.append(Paragraph("Weekly shopping list", styles["subheading"]))
        for line in week["shopping_list"]:
            story.append(Paragraph(f"• {line}", styles["body"]))
        if week["number"] != len(plan["weeks"]):
            story.append(PageBreak())

    doc.build(story)
    return buffer.getvalue()
