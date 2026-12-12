from config import (
    INGREDIENT_SLOTS,
    INGREDIENT_STACK,
    POTION_SLOTS,
    POTION_STACK
)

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
    get_gold
)


def main():
    print("=== ALCHEMIST RPG ===")
    print("You are an alchemist. Create potions and earn gold!")
    print("Your goal is to earn 1000 gold in 10 days.")

    start_day()

    while True:
        status = check_game()

        if status == "WIN":
            print("\nCONGRATULATIONS! YOU WON!")
            print("You collected", get_gold(), "gold!")
            break

        elif status == "LOSE":
            print("\nGAME OVER!")
            print("You didn't collect enough gold.")
            print("Your gold:", get_gold())
            break

        print("\nChoose an action:")
        print("1 - Show status")
        print("2 - Show ingredients inventory")
        print("3 - Show potions inventory")
        print("4 - Show recipes")
        print("5 - Craft potion")
        print("6 - End day (sell potions)")
        print("0 - Exit game")

        try:
            choice = input("Your choice: ").strip()

            if choice == "1":
                show_status()

            elif choice == "2":
                print("\n--- INGREDIENTS ---")
                show_inventory(
                    ingredients,
                    INGREDIENT_SLOTS,
                    INGREDIENT_STACK
                )

            elif choice == "3":
                print("\n--- POTIONS ---")
                show_inventory(
                    potions,
                    POTION_SLOTS,
                    POTION_STACK
                )

            elif choice == "4":
                show_recipes()

            elif choice == "5":
                number = int(input("Enter potion number (1-50): "))
                craft_potion(number)

            elif choice == "6":
                end_day()

            elif choice == "0":
                print("Exiting game...")
                break

            else:
                raise ValueError("Choose a number from 0 to 6!")

        except ValueError as error:
            print("Input error:", error)


if __name__ == "__main__":
    main()
