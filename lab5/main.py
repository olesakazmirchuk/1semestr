from config import INGREDIENT_SLOTS, INGREDIENT_STACK, POTION_SLOTS, POTION_STACK
from inventory import show_inventory
from game_logic import (
    ingredients,
    potions,
    start_day,
    show_recipes,
    craft_potion,
    show_status,
    end_day,
    check_game,
)


def main():
    print("=== ALCHEMIST RPG ===")
    start_day()

    while True:
        try:
            status = check_game()
            if status == "WIN":
                print("\nCONGRATULATIONS! You earned enough gold and won the game!")
                break
            elif status == "LOSE":
                print("\nGAME OVER! Time ran out and you didn't collect enough gold.")
                break

            print("\nChoose an action:")
            print("1 - Show status")
            print("2 - Show ingredients inventory")
            print("3 - Show potions inventory")
            print("4 - Show recipes")
            print("5 - Craft potion")
            print("6 - End day (sell potions)")
            print("0 - Exit game")

            choice = input("Your choice: ").strip()

            if choice == "1":
                show_status()
            elif choice == "2":
                print("\n--- INGREDIENTS ---")
                show_inventory(ingredients, INGREDIENT_SLOTS, INGREDIENT_STACK)
            elif choice == "3":
                print("\n--- POTIONS ---")
                show_inventory(potions, POTION_SLOTS, POTION_STACK)
            elif choice == "4":
                show_recipes()
            elif choice == "5":
                num = int(input("Enter potion number (1-50): "))
                craft_potion(num)
            elif choice == "6":
                end_day()
            elif choice == "0":
                print("Exiting game...")
                break
            else:
                raise ValueError("Unknown command! Enter a number from 0 to 6.")

        except ValueError as error:
            print("Input error:", error)
        except Exception as error:
            print("Unexpected error:", error)


if __name__ == "__main__":
    main()

