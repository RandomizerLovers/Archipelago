from typing import Dict

from BaseClasses import Item, ItemClassification

BASE_ITEM_ID = 220_000_000

FUEL = 0x0A  # in-game fallback value for Archipelago-native (foreign) items


class SolarJetmanItem(Item):
    game: str = "Solar Jetman"

    def __init__(self, name: str, classification: ItemClassification,
                 code: int | None, player: int, game_value: int | None = None) -> None:
        super().__init__(name, classification, code, player)
        # The in-game item value this AP item writes into a planet item slot.
        self.game_value = game_value


class ItemData:
    __slots__ = ("game_value", "classification", "count")

    def __init__(self, game_value: int, classification: ItemClassification, count: int = 1) -> None:
        self.game_value = game_value
        self.classification = classification
        self.count = count


# AP item -> (in-game value, classification, vanilla count).
# Counts sum to 259, exactly matching the number of item slots (locations),
# so a solo/preset game only ever contains physically representable items.
item_table: Dict[str, ItemData] = {
    # Progression
    "Golden Warpship Part": ItemData(0x12, ItemClassification.progression, 13),
    "Planet 2 Special Warp": ItemData(0x1A, ItemClassification.progression, 1),

    # Progression (Warp Pieces also gate the planet 2 middle section, which
    # can hold golden warpship parts, so they are progression-classified)
    "Warp Piece": ItemData(0x11, ItemClassification.progression, 35),

    # Useful (affect the planet run)
    "Fuel": ItemData(0x0A, ItemClassification.useful, 50),
    "Fuel Tank": ItemData(0x0B, ItemClassification.useful, 25),
    "Extra Life": ItemData(0x01, ItemClassification.useful, 26),
    "Radio": ItemData(0x0C, ItemClassification.useful, 21),
    "Star Chart": ItemData(0x06, ItemClassification.useful, 1),
    "Shield": ItemData(0x03, ItemClassification.useful, 1),
    "Booster": ItemData(0x04, ItemClassification.useful, 1),

    # Filler (currency and score)
    "Crystal": ItemData(0x0F, ItemClassification.filler, 13),
    "Large Crystal": ItemData(0x10, ItemClassification.filler, 36),
    "Points": ItemData(0x05, ItemClassification.filler, 3),
    "Bonus Points": ItemData(0x09, ItemClassification.filler, 29),
    "Minigame Cartridge": ItemData(0x1B, ItemClassification.filler, 4),

    # Traps (replace filler above when the traps option is enabled)
    "Pod Crash": ItemData(0x02, ItemClassification.trap, 0),
}

# event item name -> the location that holds it (fixed placement)
event_table: Dict[str, str] = {
    "Return to Earth": "Tow the Golden Warpship Home",
}

item_name_to_id: Dict[str, int] = {
    name: BASE_ITEM_ID + i for i, name in enumerate(item_table)
}

item_name_groups: Dict[str, set] = {
    "Progression": {name for name, data in item_table.items()
                    if data.classification == ItemClassification.progression},
    "Currency": {"Crystal", "Large Crystal"},
    "Fuel Items": {"Fuel", "Fuel Tank"},
    "Traps": {name for name, data in item_table.items()
              if data.classification == ItemClassification.trap},
}


def get_game_value(item: Item) -> int:
    """In-game item value for any item, foreign ones included."""
    return getattr(item, "game_value", None) or FUEL
