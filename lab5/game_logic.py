import random

from config import (
    INGREDIENTS_POOL,
    POTIONS_POOL,
    RECIPE,
    WIN_GOLD,
    MAX_DAYS,
    DAILY_INGREDIENTS,
    INGREDIENT_SLOTS,
    POTION_SLOTS,
    INGREDIENT_STACK,
    POTION_STACK
)

from inventory import add_item, remove_item, count_slots


day = 1
gold = 0

ingredients = {}
potions = {}


def start_day():
    print("\nDAY", day)

    for i in range(DAILY_INGREDIENTS):
        name = random.choice(list(INGREDIENTS_POOL.keys()))

        if add_item(
            ingredients, name, 1,
            INGREDIENT_SLOTS, INGREDIENT_STACK
        ):
            print("Received:", name)


def show_recipes():
    print("\n--- RECIPES ---")

    for name, recipe in RECIPE.items():
        print(name, ":", recipe[0], "+", recipe[1])


def craft_potion(number):
    try:
        if number < 1 or number > 50:
            raise ValueError("Wrong potion number!")

        name = "Potion_" + str(number)
        recipe = RECIPE[name]

        for item in recipe:
            if ingredients.get(item, 0) < 1:
                raise ValueError("Not enough ingredients: " + item)

        if not add_item(
            potions, name, 1,
            POTION_SLOTS, POTION_STACK
        ):
            return

        for item in recipe:
            remove_item(ingredients, item, 1)

        print("Potion created:", name)

    except (ValueError, KeyError) as error:
        print("Crafting error:", error)


def sell_potions():
    global gold

    total = 0

    for name, quantity in potions.items():
        price = POTIONS_POOL[name] * quantity
        total += price

        print("Sold", name, "x", quantity, "for", price)

    gold += total
    potions.clear()

    print("Earned:", total, "gold")
    print("Total gold:", gold)


def show_status():
    print("\n--- PLAYER STATUS ---")
    print("Day:", day, "/", MAX_DAYS)
    print("Gold:", gold, "/", WIN_GOLD)

    print(
        "Ingredients:",
        count_slots(ingredients, INGREDIENT_STACK),
        "/", INGREDIENT_SLOTS
    )

    print(
        "Potions:",
        count_slots(potions, POTION_STACK),
        "/", POTION_SLOTS
    )

def check_game():
    if gold >= WIN_GOLD:
        return "WIN"

    if day > MAX_DAYS:
        return "LOSE"

    return "PLAY"


def end_day():
    global day

    print("\n--- END OF DAY ---")

    sell_potions()
    day += 1

    if day <= MAX_DAYS:
        start_day()
        
        
def get_gold():
    return gold
