"""Regression tests for the planner preview and PDF output."""

from __future__ import annotations

import re
import unittest

from app import app
from planner_data import get_meals_by_category
from planner_service import (
    PersonPlanRequest,
    PlanRequest,
    build_four_week_plan,
    build_plan_pdf,
)


class PlannerFlowTests(unittest.TestCase):
    """Exercise the main planner flows exposed by the Flask app."""

    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        cls.filtered_meals = get_meals_by_category(["gluten-free", "dairy-free"])
        cls.all_meals = get_meals_by_category()

    def test_preview_includes_filter_hooks_and_page_cards(self):
        """Preview renders the planner UI hooks and tabbed pages."""
        breakfast = self.filtered_meals["breakfast"][0]["name"]
        lunch = self.filtered_meals["lunch"][0]["name"]
        dinner = self.filtered_meals["dinner"][0]["name"]

        response = self.client.post(
            "/plan",
            data={
                "person_names": ["Alex", "Sam"],
                "person_calories": ["2000", "1800"],
                "restrictions": ["gluten-free", "dairy-free"],
                "breakfasts": [breakfast],
                "lunches": [lunch],
                "dinners": [dinner],
            },
        )

        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("planner.js", page)
        self.assertIn("data-meal-filter-form", page)
        self.assertIn("data-meal-card", page)
        self.assertEqual(page.count("picker-accordion"), 4)
        self.assertIn("Auto-generated", page)
        self.assertIn("Weetabix + milk", page)
        self.assertIn("data-page-tabs", page)
        self.assertEqual(page.count('data-page-target='), 5)
        self.assertIn('data-plan-page="portion-guide"', page)
        self.assertEqual(page.count('data-plan-page="week-'), 4)
        self.assertIn("Household calories: 3800 kcal", page)
        self.assertIn("Alex", page)
        self.assertIn("Sam", page)

    def test_preview_rejects_meals_outside_active_restrictions(self):
        """Restricted previews reject meals that no longer satisfy the filter."""
        filtered_breakfast_names = {meal["name"] for meal in self.filtered_meals["breakfast"]}
        invalid_breakfast = next(
            meal["name"]
            for meal in self.all_meals["breakfast"]
            if meal["name"] not in filtered_breakfast_names
        )
        lunch = self.filtered_meals["lunch"][0]["name"]
        dinner = self.filtered_meals["dinner"][0]["name"]

        response = self.client.post(
            "/plan",
            data={
                "person_names": ["Alex"],
                "person_calories": ["2000"],
                "restrictions": ["gluten-free", "dairy-free"],
                "breakfasts": [invalid_breakfast],
                "lunches": [lunch],
                "dinners": [dinner],
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("selected breakfasts no longer exists", response.get_data(as_text=True))

    def test_pdf_has_one_portion_page_and_four_week_pages(self):
        """Generated PDFs keep the expected five-page structure."""
        breakfast = self.filtered_meals["breakfast"][0]["name"]
        lunch = self.filtered_meals["lunch"][0]["name"]
        dinner = self.filtered_meals["dinner"][0]["name"]
        plan = build_four_week_plan(
            PlanRequest(
                people=[
                    PersonPlanRequest(name="Alex", daily_calories=2000),
                    PersonPlanRequest(name="Sam", daily_calories=1800),
                ],
                breakfasts=[breakfast],
                lunches=[lunch],
                dinners=[dinner],
            )
        )

        pdf_bytes = build_plan_pdf(plan)
        page_markers = re.findall(br"/Type\s*/Page\b", pdf_bytes)

        self.assertEqual(len(page_markers), 5)


if __name__ == "__main__":
    unittest.main()
