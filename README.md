# diet-planner

Diet planner for different calorie targets covering 4 weeks.

## App

This repo now includes a small Flask app that lets someone:

- enter a daily calorie target
- choose the breakfasts, lunches, and dinners they want to use
- preview a generated 4-week meal plan
- download a printable PDF version of that plan

The app uses the meal examples and portion sizes already in this repo as its source data.

## Run locally

1. Create and activate a virtual environment.
2. Install the dependencies:

	```bash
	pip install -r requirements.txt
	```

3. Start the app:

	```bash
	flask --app app run --debug
	```

4. Open the local URL shown by Flask in your browser.

## Notes

- Portion sizes are interpolated from the existing 1500, 2200, and 2500 calorie examples.
- The weekly shopping list is generated from the selected portions used across that week's schedule.
- The original markdown files remain in the repo as the source reference for the meal data.
