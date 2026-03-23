class Inventory:
    def __init__(self):
        self.items = []

    def add_item(self, item):
        self.items.append(item)
        print(f"Added: {item.name}")

    def remove_item(self, item_name):
        for item in self.items:
            if item.name == item_name:
                self.items.remove(item)
                print(f"Removed: {item.name}")
                return
        print("Item not found!")

    def view_inventory(self):
        if not self.items:
            print("Inventory is empty.")
        else:
            print("Inventory:")
            for item in self.items:
                print(item)

# Example Game Loop
def game_loop():
    inventory = Inventory()

    # Create some items
    sword = Item("Sword", "Weapon", "A sharp sword.")
    potion = Item("Health Potion", "Consumable", "Restores health.")

    # Add items to inventory
    inventory.add_item(sword)
    inventory.add_item(potion)

    # View inventory
    inventory.view_inventory()

    # Remove an item
    inventory.remove_item("Sword")
    inventory.view_inventory()

game_loop()
