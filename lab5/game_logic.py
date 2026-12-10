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
    POTION_STACK,
)
from inventory import add_item, remove_item, count_slots

day = 1
gold = 0

ingredients = {}
potions = {}


def start_day():
    try:
        print("\nDAY", day)

        for i in range(DAILY_INGREDIENTS):
            name = random.choice(list(INGREDIENTS_POOL.keys()))

            if add_item(ingredients, name, 1, INGREDIENT_SLOTS, INGREDIENT_STACK):
                print("Received:", name)

    except Exception as error:
        print("Day error:", error)


def show_recipes():
    try:
        print("\n--- RECIPES ---")
        for name, recipe in RECIPE.items():
            print(name, ":", recipe[0], "+", recipe[1])
    except Exception as error:
        print("Recipes error:", error)


def craft_potion(number):
    try:
        name = "Potion_" + str(number)

        if number < 1 or number > 50:
            raise ValueError("Wrong potion number!")

        recipe = RECIPE[name]

        for item in recipe:
            if ingredients.get(item, 0) < recipe.count(item):
                raise ValueError("Not enough ingredients: " + item)

        if not add_item(potions, name, 1, POTION_SLOTS, POTION_STACK):
            return

        for item in recipe:
            remove_item(ingredients, item, 1)

        print("Potion created:", name)

    except (ValueError, KeyError) as error:
        print("Crafting error:", error)


def sell_potions():
    global gold

    try:
        total = 0

        for name, quantity in potions.items():
            price = POTIONS_POOL[name] * quantity
            total += price
            print("Sold", name, "x", quantity, "for", price)

        gold += total
        potions.clear()

        print("Earned:", total, "gold")
        print("Total gold:", gold)

    except KeyError as error:
        print("Sale error:", error)


def show_status():
    try:
        print("\n--- PLAYER STATUS ---")
        print("Day:", day, "/", MAX_DAYS)
        print("Gold:", gold, "/", WIN_GOLD)

        print("Ingredients:",
              count_slots(ingredients, INGREDIENT_STACK),
              "/", INGREDIENT_SLOTS)

        print("Potions:",
              count_slots(potions, POTION_STACK),
              "/", POTION_SLOTS)
    except Exception as error:
        print("Status error:", error)


def check_game():
    try:
        if gold >= WIN_GOLD:
            return "WIN"

        if day > MAX_DAYS:
            return "LOSE"

        return "PLAY"
    except Exception as error:
        print("Check game error:", error)
        return "PLAY"


def end_day():
    global day

    try:
        sell_potions()
        day += 1

        if check_game() == "PLAY":
            start_day()

    except Exception as error:
        print("End day error:", error)
