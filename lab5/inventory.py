def count_slots(inventory, stack):
    slots = 0

    for quantity in inventory.values():
        slots += (quantity + stack - 1) // stack

    return slots


def add_item(inventory, name, count, max_slots, stack):
    try:
        if count <= 0:
            raise ValueError("Wrong amount!")

        current = inventory.get(name, 0)

        old_slots = (current + stack - 1) // stack
        new_slots = (current + count + stack - 1) // stack

        total_slots = count_slots(inventory, stack)
        free_slots = total_slots - old_slots + new_slots

        if free_slots > max_slots:
            raise IndexError("Inventory is full!")

        inventory[name] = current + count
        return True

    except (ValueError, IndexError) as error:
        print("Inventory error:", error)
        return False


def remove_item(inventory, name, count):
    try:
        if name not in inventory:
            raise KeyError("Item not found!")

        if count <= 0 or inventory[name] < count:
            raise ValueError("Not enough items!")

        inventory[name] -= count

        if inventory[name] == 0:
            del inventory[name]

        return True

    except (KeyError, ValueError) as error:
        print("Removal error:", error)
        return False


def show_inventory(inventory, max_slots, stack):
    print("Slots:", count_slots(inventory, stack), "/", max_slots)

    if not inventory:
        print("Inventory is empty.")
        return

    for name, quantity in inventory.items():
        used_slots = (quantity + stack - 1) // stack
        print(f"- {name}: {quantity} pcs ({used_slots} slot(s))")
