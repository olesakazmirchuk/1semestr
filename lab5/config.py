import random
INGREDIENTS_POOL = {}
POTIONS_POOL = {}
RECIPE = {}

for i in range(1, 205):
    INGREDIENTS_POOL[f"Ingredient_{i}"] = random.randint(5, 20)

for i in range(1, 51):
    POTIONS_POOL[f"Potion_{i}"] = random.randint(40, 150)

_ingredient_names = list(INGREDIENTS_POOL.keys())

for i in range(1, 51):
    RECIPE[f"Potion_{i}"] = [
        _ingredient_names[i * 3 % 204],
        _ingredient_names[i * 7 % 204]
    ]

WIN_GOLD = 1000
MAX_DAYS = 10
DAILY_INGREDIENTS = 5

INGREDIENT_SLOTS = 25
POTION_SLOTS = 10

INGREDIENT_STACK = 25
POTION_STACK = 10
