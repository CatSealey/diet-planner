from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from planner_data import DAY_NAMES, MEAL_SPLIT_RATIOS, PROFILE_CALORIES, get_meals_by_name


@dataclass(frozen=True)
class PlanRequest:
    daily_calories: int
    breakfasts: list[str]
    lunches: list[str]
    dinners: list[str]


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(value, upper))


def interpolate_value(value: float, lower_key: int, upper_key: int, lower_value: float, upper_value: float) -> float:
    if lower_key == upper_key:
        return lower_value
    ratio = (value - lower_key) / (upper_key - lower_key)
    return lower_value + ((upper_value - lower_value) * ratio)


def get_anchor_profiles(daily_calories: int) -> tuple[int, int]:
    bounded = int(clamp(daily_calories, PROFILE_CALORIES[0], PROFILE_CALORIES[-1]))
    for lower, upper in zip(PROFILE_CALORIES, PROFILE_CALORIES[1:]):
        if lower <= bounded <= upper:
            return lower, upper
    return PROFILE_CALORIES[-1], PROFILE_CALORIES[-1]


def format_quantity(quantity: float, unit: str) -> str:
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


def scale_meal(meal_name: str, daily_calories: int, meal_lookup: dict[str, dict] | None = None) -> dict[str, Any]:
    lookup = meal_lookup or get_meals_by_name()
    meal = lookup[meal_name]
    lower_key, upper_key = get_anchor_profiles(daily_calories)
    lower_profile = meal["profiles"][lower_key]
    upper_profile = meal["profiles"][upper_key]
    bounded_calories = clamp(daily_calories, PROFILE_CALORIES[0], PROFILE_CALORIES[-1])

    components = []
    for lower_component, upper_component in zip(lower_profile["components"], upper_profile["components"]):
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
    return options[index % len(options)]


def rotate_pair(options: list[str], week_index: int) -> tuple[str, str]:
    first = rotate_pick(options, week_index * 2)
    second = rotate_pick(options, (week_index * 2) + 1)
    return first, second


def add_to_shopping_list(shopping: defaultdict[tuple[str, str], float], meal: dict[str, Any], multiplier: int = 1) -> None:
    for component in meal["components"]:
        shopping[(component["name"], component["unit"])] += component["quantity"] * multiplier


def build_shopping_list(items: defaultdict[tuple[str, str], float]) -> list[str]:
    lines = []
    for (name, unit), quantity in sorted(items.items()):
        lines.append(f"{format_quantity(quantity, unit)} {name.lower()}")
    return lines


def build_portion_summary(plan_request: PlanRequest) -> dict[str, list[dict[str, Any]]]:
    meal_lookup = get_meals_by_name()
    return {
        "breakfasts": [scale_meal(name, plan_request.daily_calories, meal_lookup) for name in plan_request.breakfasts],
        "lunches": [scale_meal(name, plan_request.daily_calories, meal_lookup) for name in plan_request.lunches],
        "dinners": [scale_meal(name, plan_request.daily_calories, meal_lookup) for name in plan_request.dinners],
        "snack": [get_snack_plan(plan_request.daily_calories)],
    }


def build_four_week_plan(plan_request: PlanRequest) -> dict[str, Any]:
    meal_lookup = get_meals_by_name()
    weeks = []
    for week_index in range(4):
        breakfast_rows = [rotate_pick(plan_request.breakfasts, (week_index * 7) + day_index) for day_index in range(7)]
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
            add_to_shopping_list(shopping, scale_meal(breakfast_name, plan_request.daily_calories, meal_lookup))
            add_to_shopping_list(shopping, scale_meal(lunch_name, plan_request.daily_calories, meal_lookup))
            add_to_shopping_list(shopping, scale_meal(dinner_name, plan_request.daily_calories, meal_lookup))
            add_to_shopping_list(shopping, get_snack_plan(plan_request.daily_calories))

        weeks.append(
            {
                "number": week_index + 1,
                "schedule": schedule,
                "shopping_list": build_shopping_list(shopping),
            }
        )

    return {
        "daily_calories": plan_request.daily_calories,
        "daily_targets": get_daily_targets(plan_request.daily_calories),
        "portion_summary": build_portion_summary(plan_request),
        "weeks": weeks,
    }


def create_pdf_styles() -> dict[str, ParagraphStyle]:
    styles = getSampleStyleSheet()
    body = ParagraphStyle("MealPlannerBody", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.5, leading=12, spaceAfter=4)
    heading = ParagraphStyle("MealPlannerHeading", parent=styles["Heading2"], textColor=colors.HexColor("#14342b"), spaceBefore=8, spaceAfter=5)
    subheading = ParagraphStyle("MealPlannerSubheading", parent=styles["Heading3"], textColor=colors.HexColor("#305a49"), spaceBefore=6, spaceAfter=4)
    title = ParagraphStyle("MealPlannerTitle", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=colors.HexColor("#10241d"), spaceAfter=8)
    return {"body": body, "heading": heading, "subheading": subheading, "title": title}


def create_schedule_table(week: dict[str, Any]) -> Table:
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


def build_plan_pdf(plan: dict[str, Any]) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title="4 Week Meal Plan")
    styles = create_pdf_styles()
    story = []

    story.append(Paragraph("4-Week Meal Plan", styles["title"]))
    story.append(Paragraph(f"Daily calories: {plan['daily_calories']} kcal", styles["body"]))
    targets = plan["daily_targets"]
    story.append(Paragraph(f"Target split: breakfast {targets['breakfast']} kcal, lunch {targets['lunch']} kcal, dinner {targets['dinner']} kcal, snack {targets['snack']} kcal.", styles["body"]))
    story.append(Spacer(1, 6))

    for label, meals in (("Breakfast options", plan["portion_summary"]["breakfasts"]), ("Lunch options", plan["portion_summary"]["lunches"]), ("Dinner options", plan["portion_summary"]["dinners"]), ("Snack", plan["portion_summary"]["snack"])):
        story.append(Paragraph(label, styles["heading"]))
        for meal in meals:
            suitability = ""
            if meal.get("suitable_for"):
                suitability = f" Suitable for: {', '.join(meal['suitable_for'])}."
            components = ", ".join(component["display"] + " " + component["name"].lower() for component in meal["components"])
            story.append(Paragraph(f"<b>{meal['name']}</b> ({meal['calories']} kcal): {components}.{suitability}", styles["body"]))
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
