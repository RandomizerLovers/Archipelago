from typing import Dict

from BaseClasses import Item, ItemClassification

from .rando.items import VANILLA_PLANET_ITEMS, ItemValue

BASE_ITEM_ID = 220_000_000

FUEL = 0x0A  # in-game fallback value for Archipelago-native (foreign) items

# Vanilla fuel cell count per planet: the most that planet's mothership can
# ever require, since vanilla is clearable with exactly its own cells. The
# generator pre-places this many Fuel items back onto each planet so every
# planet stays clearable after the global shuffle.
PLANET_FUEL_CELLS: Dict[int, int] = {
    int(planet): sum(1 for value in values if value == ItemValue.FUEL)
    for planet, values in VANILLA_PLANET_ITEMS.items()
}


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
    # Progression. One part is pre-placed back onto each planet: the game
    # checks for a delivered part to clear a planet, and a shuffled-off-world
    # part would make that planet's exit unpassable. The warpship needs the
    # 12 regular planets' parts; Planet 13's is bonus.
    "Golden Warpship Part": ItemData(0x12, ItemClassification.progression, 13),
    "Planet 2 Special Warp": ItemData(0x1A, ItemClassification.progression, 1),

    # Useful (Warp Pieces make in-planet warping easier in-game, but no logic
    # rule requires them: planet 2's middle section is optional and the
    # planet-clearing rules never depend on them)
    "Warp Piece": ItemData(0x11, ItemClassification.useful, 35),

    # Progression (the mothership fuel requirement is part of the planet
    # exit rules, so Fuel must be progression-classified; PLANET_FUEL_CELLS
    # of these are pre-placed on each planet to keep it clearable there)
    "Fuel": ItemData(0x0A, ItemClassification.progression, 50),
    "Fuel Tank": ItemData(0x0B, ItemClassification.useful, 25),
    "Extra Life": ItemData(0x01, ItemClassification.useful, 26),
    "Radio": ItemData(0x0C, ItemClassification.useful, 22),
    # Useful (each a vanilla unique; with the Progression Logic option these
    # three are pre-placed as route anchors: Shield -> Planet 1, Star Chart
    # and Booster -> Planet 2's main surface)
    "Star Chart": ItemData(0x06, ItemClassification.useful, 1),
    "Shield": ItemData(0x03, ItemClassification.useful, 1),
    "Booster": ItemData(0x04, ItemClassification.useful, 1),

    # Filler (currency and score)
    "Crystal": ItemData(0x0F, ItemClassification.filler, 13),
    "Large Crystal": ItemData(0x10, ItemClassification.filler, 36),
    "Points": ItemData(0x05, ItemClassification.filler, 2),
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
    """In-game item value for any item, foreign ones included.

    An explicit ``None`` check (not ``or``) so a legitimate game_value of 0
    is preserved; only Archipelago-native (foreign) items, which carry no
    game_value, fall back to FUEL.
    """
    value = getattr(item, "game_value", None)
    return FUEL if value is None else value
