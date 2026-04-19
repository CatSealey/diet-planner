from __future__ import annotations

BREAKFASTS = [
    {
        "name": "Weetabix + milk",
        "category": "breakfast",
        "profiles": {
            1500: {"calories": 300, "components": [{"name": "Weetabix biscuits", "quantity": 3, "unit": "biscuits"}, {"name": "Milk", "quantity": 200, "unit": "ml"}]},
            2200: {"calories": 400, "components": [{"name": "Weetabix biscuits", "quantity": 4, "unit": "biscuits"}, {"name": "Milk", "quantity": 350, "unit": "ml"}]},
            2500: {"calories": 450, "components": [{"name": "Weetabix biscuits", "quantity": 5, "unit": "biscuits"}, {"name": "Milk", "quantity": 350, "unit": "ml"}]},
        },
    },
    {
        "name": "Bran Flakes + milk",
        "category": "breakfast",
        "profiles": {
            1500: {"calories": 300, "components": [{"name": "Bran flakes", "quantity": 55, "unit": "g"}, {"name": "Milk", "quantity": 200, "unit": "ml"}]},
            2200: {"calories": 400, "components": [{"name": "Bran flakes", "quantity": 85, "unit": "g"}, {"name": "Milk", "quantity": 300, "unit": "ml"}]},
            2500: {"calories": 450, "components": [{"name": "Bran flakes", "quantity": 100, "unit": "g"}, {"name": "Milk", "quantity": 350, "unit": "ml"}]},
        },
    },
    {
        "name": "Cornflakes + milk",
        "category": "breakfast",
        "profiles": {
            1500: {"calories": 300, "components": [{"name": "Cornflakes", "quantity": 55, "unit": "g"}, {"name": "Milk", "quantity": 200, "unit": "ml"}]},
            2200: {"calories": 400, "components": [{"name": "Cornflakes", "quantity": 85, "unit": "g"}, {"name": "Milk", "quantity": 300, "unit": "ml"}]},
            2500: {"calories": 450, "components": [{"name": "Cornflakes", "quantity": 100, "unit": "g"}, {"name": "Milk", "quantity": 350, "unit": "ml"}]},
        },
    },
    {
        "name": "Greek yogurt + granola",
        "category": "breakfast",
        "profiles": {
            1500: {"calories": 300, "components": [{"name": "Greek yogurt", "quantity": 200, "unit": "g"}, {"name": "Granola", "quantity": 25, "unit": "g"}]},
            2200: {"calories": 400, "components": [{"name": "Greek yogurt", "quantity": 250, "unit": "g"}, {"name": "Granola", "quantity": 45, "unit": "g"}]},
            2500: {"calories": 450, "components": [{"name": "Greek yogurt", "quantity": 300, "unit": "g"}, {"name": "Granola", "quantity": 50, "unit": "g"}]},
        },
    },
]

LUNCHES = [
    {
        "name": "Chicken Wraps",
        "category": "lunch",
        "profiles": {
            1500: {"calories": 492, "components": [{"name": "Cooked chicken", "quantity": 100, "unit": "g"}, {"name": "Wraps", "quantity": 1.5, "unit": "wraps"}, {"name": "Salad", "quantity": 80, "unit": "g"}, {"name": "Light mayo", "quantity": 15, "unit": "g"}]},
            2200: {"calories": 728, "components": [{"name": "Cooked chicken", "quantity": 170, "unit": "g"}, {"name": "Wraps", "quantity": 2, "unit": "wraps"}, {"name": "Salad", "quantity": 100, "unit": "g"}, {"name": "Light mayo", "quantity": 25, "unit": "g"}]},
            2500: {"calories": 836, "components": [{"name": "Cooked chicken", "quantity": 170, "unit": "g"}, {"name": "Wraps", "quantity": 2.5, "unit": "wraps"}, {"name": "Salad", "quantity": 120, "unit": "g"}, {"name": "Light mayo", "quantity": 30, "unit": "g"}]},
        },
    },
    {
        "name": "Ham and Cheese Sandwiches",
        "category": "lunch",
        "profiles": {
            1500: {"calories": 508, "components": [{"name": "Bread", "quantity": 120, "unit": "g"}, {"name": "Ham", "quantity": 50, "unit": "g"}, {"name": "Cheese", "quantity": 25, "unit": "g"}, {"name": "Salad", "quantity": 40, "unit": "g"}, {"name": "Light mayo", "quantity": 10, "unit": "g"}]},
            2200: {"calories": 744, "components": [{"name": "Bread", "quantity": 180, "unit": "g"}, {"name": "Ham", "quantity": 70, "unit": "g"}, {"name": "Cheese", "quantity": 35, "unit": "g"}, {"name": "Salad", "quantity": 60, "unit": "g"}, {"name": "Light mayo", "quantity": 15, "unit": "g"}]},
            2500: {"calories": 860, "components": [{"name": "Bread", "quantity": 200, "unit": "g"}, {"name": "Ham", "quantity": 90, "unit": "g"}, {"name": "Cheese", "quantity": 40, "unit": "g"}, {"name": "Salad", "quantity": 80, "unit": "g"}, {"name": "Light mayo", "quantity": 20, "unit": "g"}]},
        },
    },
    {
        "name": "Sandwiches",
        "category": "lunch",
        "profiles": {
            1500: {"calories": 500, "components": [{"name": "Bread", "quantity": 120, "unit": "g"}, {"name": "Sandwich filling protein", "quantity": 100, "unit": "g"}, {"name": "Salad", "quantity": 40, "unit": "g"}, {"name": "Light mayo", "quantity": 10, "unit": "g"}]},
            2200: {"calories": 750, "components": [{"name": "Bread", "quantity": 180, "unit": "g"}, {"name": "Sandwich filling protein", "quantity": 150, "unit": "g"}, {"name": "Salad", "quantity": 60, "unit": "g"}, {"name": "Light mayo", "quantity": 15, "unit": "g"}]},
            2500: {"calories": 850, "components": [{"name": "Bread", "quantity": 200, "unit": "g"}, {"name": "Sandwich filling protein", "quantity": 170, "unit": "g"}, {"name": "Salad", "quantity": 80, "unit": "g"}, {"name": "Light mayo", "quantity": 20, "unit": "g"}]},
        },
    },
    {
        "name": "Beans on Toast",
        "category": "lunch",
        "profiles": {
            1500: {"calories": 505, "components": [{"name": "Bread", "quantity": 100, "unit": "g"}, {"name": "Baked beans", "quantity": 250, "unit": "g"}, {"name": "Cheese", "quantity": 15, "unit": "g"}]},
            2200: {"calories": 748, "components": [{"name": "Bread", "quantity": 150, "unit": "g"}, {"name": "Baked beans", "quantity": 350, "unit": "g"}, {"name": "Cheese", "quantity": 25, "unit": "g"}]},
            2500: {"calories": 846, "components": [{"name": "Bread", "quantity": 180, "unit": "g"}, {"name": "Baked beans", "quantity": 380, "unit": "g"}, {"name": "Cheese", "quantity": 25, "unit": "g"}]},
        },
    },
    {
        "name": "Soup and bread",
        "category": "lunch",
        "profiles": {
            1500: {"calories": 512, "components": [{"name": "Soup", "quantity": 350, "unit": "g"}, {"name": "Bread", "quantity": 120, "unit": "g"}, {"name": "Butter or spread", "quantity": 10, "unit": "g"}]},
            2200: {"calories": 738, "components": [{"name": "Soup", "quantity": 450, "unit": "g"}, {"name": "Bread", "quantity": 180, "unit": "g"}, {"name": "Butter or spread", "quantity": 15, "unit": "g"}]},
            2500: {"calories": 843, "components": [{"name": "Soup", "quantity": 500, "unit": "g"}, {"name": "Bread", "quantity": 200, "unit": "g"}, {"name": "Butter or spread", "quantity": 20, "unit": "g"}]},
        },
    },
    {
        "name": "Jacket Potato with Tuna Mayo",
        "category": "lunch",
        "profiles": {
            1500: {"calories": 490, "components": [{"name": "Cooked potato", "quantity": 350, "unit": "g"}, {"name": "Drained tuna", "quantity": 100, "unit": "g"}, {"name": "Light mayo", "quantity": 20, "unit": "g"}, {"name": "Side salad", "quantity": 80, "unit": "g"}]},
            2200: {"calories": 772, "components": [{"name": "Cooked potato", "quantity": 600, "unit": "g"}, {"name": "Drained tuna", "quantity": 140, "unit": "g"}, {"name": "Light mayo", "quantity": 25, "unit": "g"}, {"name": "Side salad", "quantity": 100, "unit": "g"}]},
            2500: {"calories": 856, "components": [{"name": "Cooked potato", "quantity": 650, "unit": "g"}, {"name": "Drained tuna", "quantity": 160, "unit": "g"}, {"name": "Light mayo", "quantity": 30, "unit": "g"}, {"name": "Side salad", "quantity": 120, "unit": "g"}]},
        },
    },
    {
        "name": "Cheese on Toast",
        "category": "lunch",
        "profiles": {
            1500: {"calories": 499, "components": [{"name": "Bread", "quantity": 110, "unit": "g"}, {"name": "Cheese", "quantity": 50, "unit": "g"}, {"name": "Tomato or chutney", "quantity": 20, "unit": "g"}]},
            2200: {"calories": 756, "components": [{"name": "Bread", "quantity": 160, "unit": "g"}, {"name": "Cheese", "quantity": 80, "unit": "g"}, {"name": "Tomato or chutney", "quantity": 30, "unit": "g"}]},
            2500: {"calories": 831, "components": [{"name": "Bread", "quantity": 190, "unit": "g"}, {"name": "Cheese", "quantity": 80, "unit": "g"}, {"name": "Tomato or chutney", "quantity": 30, "unit": "g"}]},
        },
    },
]

DINNERS = [
    {
        "name": "Chicken Rice",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 529, "components": [{"name": "Cooked chicken", "quantity": 105, "unit": "g"}, {"name": "Cooked rice", "quantity": 165, "unit": "g"}, {"name": "Cooked veg", "quantity": 150, "unit": "g"}, {"name": "Oil or sauce", "quantity": 10, "unit": "g"}]},
            2200: {"calories": 753, "components": [{"name": "Cooked chicken", "quantity": 155, "unit": "g"}, {"name": "Cooked rice", "quantity": 240, "unit": "g"}, {"name": "Cooked veg", "quantity": 200, "unit": "g"}, {"name": "Oil or sauce", "quantity": 13, "unit": "g"}]},
            2500: {"calories": 869, "components": [{"name": "Cooked chicken", "quantity": 170, "unit": "g"}, {"name": "Cooked rice", "quantity": 270, "unit": "g"}, {"name": "Cooked veg", "quantity": 250, "unit": "g"}, {"name": "Oil or sauce", "quantity": 17, "unit": "g"}]},
        },
    },
    {
        "name": "Chicken Couscous",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 524, "components": [{"name": "Cooked chicken", "quantity": 130, "unit": "g"}, {"name": "Cooked couscous", "quantity": 220, "unit": "g"}, {"name": "Cooked veg", "quantity": 180, "unit": "g"}]},
            2200: {"calories": 744, "components": [{"name": "Cooked chicken", "quantity": 180, "unit": "g"}, {"name": "Cooked couscous", "quantity": 330, "unit": "g"}, {"name": "Cooked veg", "quantity": 220, "unit": "g"}]},
            2500: {"calories": 874, "components": [{"name": "Cooked chicken", "quantity": 210, "unit": "g"}, {"name": "Cooked couscous", "quantity": 390, "unit": "g"}, {"name": "Cooked veg", "quantity": 260, "unit": "g"}]},
        },
    },
    {
        "name": "Turkey Pasta",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 535, "components": [{"name": "Cooked turkey", "quantity": 110, "unit": "g"}, {"name": "Cooked pasta", "quantity": 180, "unit": "g"}, {"name": "Veg", "quantity": 100, "unit": "g"}, {"name": "Passata sauce", "quantity": 100, "unit": "g"}]},
            2200: {"calories": 793, "components": [{"name": "Cooked turkey", "quantity": 160, "unit": "g"}, {"name": "Cooked pasta", "quantity": 280, "unit": "g"}, {"name": "Veg", "quantity": 120, "unit": "g"}, {"name": "Passata sauce", "quantity": 130, "unit": "g"}]},
            2500: {"calories": 890, "components": [{"name": "Cooked turkey", "quantity": 180, "unit": "g"}, {"name": "Cooked pasta", "quantity": 310, "unit": "g"}, {"name": "Veg", "quantity": 150, "unit": "g"}, {"name": "Passata sauce", "quantity": 150, "unit": "g"}]},
        },
    },
    {
        "name": "Chicken and Potatoes",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 544, "components": [{"name": "Cooked chicken", "quantity": 140, "unit": "g"}, {"name": "Cooked potatoes", "quantity": 300, "unit": "g"}, {"name": "Cooked veg", "quantity": 150, "unit": "g"}]},
            2200: {"calories": 801, "components": [{"name": "Cooked chicken", "quantity": 190, "unit": "g"}, {"name": "Cooked potatoes", "quantity": 480, "unit": "g"}, {"name": "Cooked veg", "quantity": 200, "unit": "g"}]},
            2500: {"calories": 912, "components": [{"name": "Cooked chicken", "quantity": 220, "unit": "g"}, {"name": "Cooked potatoes", "quantity": 530, "unit": "g"}, {"name": "Cooked veg", "quantity": 250, "unit": "g"}]},
        },
    },
    {
        "name": "Beef Chilli with Rice",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 517, "components": [{"name": "Cooked beef chilli", "quantity": 200, "unit": "g"}, {"name": "Cooked rice", "quantity": 140, "unit": "g"}, {"name": "Extra veg", "quantity": 100, "unit": "g"}]},
            2200: {"calories": 765, "components": [{"name": "Cooked beef chilli", "quantity": 300, "unit": "g"}, {"name": "Cooked rice", "quantity": 210, "unit": "g"}, {"name": "Extra veg", "quantity": 120, "unit": "g"}]},
            2500: {"calories": 890, "components": [{"name": "Cooked beef chilli", "quantity": 350, "unit": "g"}, {"name": "Cooked rice", "quantity": 240, "unit": "g"}, {"name": "Extra veg", "quantity": 150, "unit": "g"}]},
        },
    },
    {
        "name": "Chicken Stir Fry",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 529, "components": [{"name": "Cooked chicken", "quantity": 120, "unit": "g"}, {"name": "Cooked noodles", "quantity": 180, "unit": "g"}, {"name": "Stir fry veg", "quantity": 180, "unit": "g"}, {"name": "Stir fry sauce", "quantity": 20, "unit": "g"}]},
            2200: {"calories": 774, "components": [{"name": "Cooked chicken", "quantity": 170, "unit": "g"}, {"name": "Cooked noodles", "quantity": 280, "unit": "g"}, {"name": "Stir fry veg", "quantity": 220, "unit": "g"}, {"name": "Stir fry sauce", "quantity": 30, "unit": "g"}]},
            2500: {"calories": 895, "components": [{"name": "Cooked chicken", "quantity": 190, "unit": "g"}, {"name": "Cooked noodles", "quantity": 330, "unit": "g"}, {"name": "Stir fry veg", "quantity": 260, "unit": "g"}, {"name": "Stir fry sauce", "quantity": 35, "unit": "g"}]},
        },
    },
    {
        "name": "Chicken Curry with Rice",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 541, "components": [{"name": "Cooked chicken", "quantity": 110, "unit": "g"}, {"name": "Cooked rice", "quantity": 150, "unit": "g"}, {"name": "Cooked veg", "quantity": 150, "unit": "g"}, {"name": "Curry sauce", "quantity": 140, "unit": "g"}]},
            2200: {"calories": 777, "components": [{"name": "Cooked chicken", "quantity": 160, "unit": "g"}, {"name": "Cooked rice", "quantity": 230, "unit": "g"}, {"name": "Cooked veg", "quantity": 200, "unit": "g"}, {"name": "Curry sauce", "quantity": 180, "unit": "g"}]},
            2500: {"calories": 896, "components": [{"name": "Cooked chicken", "quantity": 180, "unit": "g"}, {"name": "Cooked rice", "quantity": 270, "unit": "g"}, {"name": "Cooked veg", "quantity": 250, "unit": "g"}, {"name": "Curry sauce", "quantity": 200, "unit": "g"}]},
        },
    },
    {
        "name": "Turkey Meatballs and Pasta",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 542, "components": [{"name": "Cooked turkey meatballs", "quantity": 110, "unit": "g"}, {"name": "Cooked pasta", "quantity": 180, "unit": "g"}, {"name": "Veg", "quantity": 120, "unit": "g"}, {"name": "Tomato sauce", "quantity": 100, "unit": "g"}]},
            2200: {"calories": 804, "components": [{"name": "Cooked turkey meatballs", "quantity": 160, "unit": "g"}, {"name": "Cooked pasta", "quantity": 280, "unit": "g"}, {"name": "Veg", "quantity": 150, "unit": "g"}, {"name": "Tomato sauce", "quantity": 130, "unit": "g"}]},
            2500: {"calories": 901, "components": [{"name": "Cooked turkey meatballs", "quantity": 180, "unit": "g"}, {"name": "Cooked pasta", "quantity": 310, "unit": "g"}, {"name": "Veg", "quantity": 180, "unit": "g"}, {"name": "Tomato sauce", "quantity": 150, "unit": "g"}]},
        },
    },
    {
        "name": "Beef and Potato Tray Bake",
        "category": "dinner",
        "profiles": {
            1500: {"calories": 543, "components": [{"name": "Cooked beef", "quantity": 110, "unit": "g"}, {"name": "Cooked potatoes", "quantity": 220, "unit": "g"}, {"name": "Cooked veg", "quantity": 150, "unit": "g"}, {"name": "Sauce or gravy", "quantity": 40, "unit": "g"}]},
            2200: {"calories": 803, "components": [{"name": "Cooked beef", "quantity": 170, "unit": "g"}, {"name": "Cooked potatoes", "quantity": 320, "unit": "g"}, {"name": "Cooked veg", "quantity": 200, "unit": "g"}, {"name": "Sauce or gravy", "quantity": 50, "unit": "g"}]},
            2500: {"calories": 878, "components": [{"name": "Cooked beef", "quantity": 180, "unit": "g"}, {"name": "Cooked potatoes", "quantity": 350, "unit": "g"}, {"name": "Cooked veg", "quantity": 250, "unit": "g"}, {"name": "Sauce or gravy", "quantity": 60, "unit": "g"}]},
        },
    },
]

MEAL_LIBRARY = BREAKFASTS + LUNCHES + DINNERS
MEALS_BY_NAME = {meal["name"]: meal for meal in MEAL_LIBRARY}
PROFILE_CALORIES = [1500, 2200, 2500]
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MEAL_SPLIT_RATIOS = {"breakfast": 0.20, "lunch": 0.34, "dinner": 0.35, "snack": 0.11}
