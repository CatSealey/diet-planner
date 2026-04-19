from __future__ import annotations

from io import BytesIO

from flask import Flask, render_template, request, send_file

from planner_data import BREAKFASTS, DINNERS, LUNCHES
from planner_service import PlanRequest, build_four_week_plan, build_plan_pdf


app = Flask(__name__)


def parse_form(form) -> tuple[PlanRequest | None, str | None]:
    calories_raw = form.get("daily_calories", "").strip()
    if not calories_raw:
        return None, "Enter a calorie target."
    try:
        daily_calories = int(calories_raw)
    except ValueError:
        return None, "Calorie target must be a whole number."

    if daily_calories < 1200 or daily_calories > 4500:
        return None, "Choose a calorie target between 1200 and 4500."

    breakfasts = form.getlist("breakfasts")
    lunches = form.getlist("lunches")
    dinners = form.getlist("dinners")
    if not breakfasts or not lunches or not dinners:
        return None, "Select at least one breakfast, one lunch, and one dinner."

    return PlanRequest(daily_calories=daily_calories, breakfasts=breakfasts, lunches=lunches, dinners=dinners), None


def get_form_state(form=None):
    if form is None:
        return {
            "daily_calories": "2200",
            "breakfasts": [meal["name"] for meal in BREAKFASTS[:3]],
            "lunches": [meal["name"] for meal in LUNCHES[:4]],
            "dinners": [meal["name"] for meal in DINNERS[:4]],
        }
    return {
        "daily_calories": form.get("daily_calories", "2200"),
        "breakfasts": form.getlist("breakfasts"),
        "lunches": form.getlist("lunches"),
        "dinners": form.getlist("dinners"),
    }


@app.get("/")
def index():
    return render_template("index.html", breakfasts=BREAKFASTS, lunches=LUNCHES, dinners=DINNERS, form_state=get_form_state(), error=None, plan=None)


@app.post("/plan")
def plan_preview():
    plan_request, error = parse_form(request.form)
    form_state = get_form_state(request.form)
    if error or plan_request is None:
        return render_template("index.html", breakfasts=BREAKFASTS, lunches=LUNCHES, dinners=DINNERS, form_state=form_state, error=error, plan=None), 400
    plan = build_four_week_plan(plan_request)
    return render_template("index.html", breakfasts=BREAKFASTS, lunches=LUNCHES, dinners=DINNERS, form_state=form_state, error=None, plan=plan)


@app.post("/download")
def download_plan():
    plan_request, error = parse_form(request.form)
    if error or plan_request is None:
        return render_template("index.html", breakfasts=BREAKFASTS, lunches=LUNCHES, dinners=DINNERS, form_state=get_form_state(request.form), error=error, plan=None), 400
    plan = build_four_week_plan(plan_request)
    pdf_bytes = build_plan_pdf(plan)
    return send_file(BytesIO(pdf_bytes), mimetype="application/pdf", as_attachment=True, download_name="4-week-meal-plan.pdf")


if __name__ == "__main__":
    app.run(debug=True)
