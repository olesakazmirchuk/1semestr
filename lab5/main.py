from config import *
from inventory import show_inventory
from game_logic import *


def show_all_inventory():
    print("\n--- INGREDIENTS ---")
    show_inventory(ingredients, INGREDIENT_SLOTS, INGREDIENT_STACK)

    print("\n--- POTIONS ---")
    show_inventory(potions, POTION_SLOTS, POTION_STACK)


def main():
    print("========================")
    print("      RPG ALCHEMIST")
    print("========================")

    print("You have", MAX_DAYS, "days.")
    print("Your goal:", WIN_GOLD, "gold.")

    start_day()

    while check_game() == "PLAY":
        try:
            print("\n1. Show inventory")
            print("2. Show recipes")
            print("3. Craft potion")
            print("4. Show status")
            print("5. End day")

            choice = input("\nChoose action: ")

            if choice == "1":
                show_all_inventory()

            elif choice == "2":
                show_recipes()

            elif choice == "3":
                number = int(input("Enter potion number (1-50): "))
                craft_potion(number)

            elif choice == "4":
                show_status()

            elif choice == "5":
                end_day()

            else:
                print("Wrong choice!")

        except ValueError:
            print("Please enter a number!")

        except Exception as error:
            print("Game error:", error)

    print("\n========================")

    if check_game() == "WIN":
        print("YOU WIN!")
        print("You saved your alchemy laboratory!")

    else:
        print("GAME OVER!")
        print("You could not save your laboratory.")

    print("Final gold:", gold)


if __name__ == "__main__":
    main()
