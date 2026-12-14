"""Archipelago world for Solar Jetman: Hunt for the Golden Warpship (NES)."""

import random
from typing import Dict, List

import settings
from BaseClasses import Item, ItemClassification, Tutorial
from worlds.AutoWorld import WebWorld, World

from . import Rom
from .items import (
    PLANET_FUEL_CELLS,
    SolarJetmanItem,
    event_table,
    get_game_value,
    item_name_groups,
    item_name_to_id,
    item_table,
)
from .locations import SolarJetmanLocation, location_name_groups, location_name_to_id, location_table
from .options import SolarJetmanOptions
from .regions import create_regions
from .rules import set_rules

FILLER_ITEM_NAMES = frozenset({"Crystal", "Large Crystal", "Points", "Bonus Points", "Minigame Cartridge"})


class SolarJetmanSettings(settings.Group):
    class RomFile(settings.UserFilePath):
        """File name of the Solar Jetman (USA) ROM"""
        description = "Solar Jetman: Hunt for the Golden Warpship (NES) ROM"
        copy_to = "Solar Jetman - Hunt for the Golden Warpship (USA).nes"

    rom_file: RomFile = RomFile(RomFile.copy_to)


class SolarJetmanWeb(WebWorld):
    theme = "space"
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up the Solar Jetman randomizer integrated into the "
        "Archipelago multiworld system.",
        "English",
        "setup_en.md",
        "setup/en",
        ["akerasi"],
    )]


class SolarJetmanWorld(World):
    """
    Solar Jetman: Hunt for the Golden Warpship (NES). You pilot a pod through
    13 hostile asteroid planets, on foot and in flight, hunting the twelve
    pieces of the Golden Warpship (plus a bonus piece on the secret planet 13)
    so you can tow the assembled ship home to Earth. Fuel is life, the
    astronaut is slow, and the last level is a nightmare.
    """
    game = "Solar Jetman"
    system = "NES"
    version = "0.1.0"
    description: str = "Randomizer for Solar Jetman: Hunt for the Golden Warpship (NES), " \
                       "built on the sj-rando library."

    topology_present = True

    options_dataclass = SolarJetmanOptions
    options: SolarJetmanOptions

    settings: SolarJetmanSettings

    item_name_to_id = item_name_to_id
    item_name_groups = item_name_groups
    location_name_to_id = location_name_to_id
    location_name_groups = location_name_groups

    web = SolarJetmanWeb()

    def create_regions(self) -> None:
        create_regions(self)

    def create_items(self) -> None:
        pool = []
        for name, data in item_table.items():
            if name == "Pod Crash":
                continue  # only placed via the traps option
            pool.extend([name] * data.count)

        if traps := self.options.traps.value:
            filler_slots = [i for i, name in enumerate(pool) if name in FILLER_ITEM_NAMES]
            trap_count = min(round(len(filler_slots) * traps / 100), len(filler_slots))
            for slot in self.random.sample(filler_slots, trap_count):
                pool[slot] = "Pod Crash"

        self.multiworld.itempool += [self.create_item(name) for name in pool]

    def create_item(self, name: str) -> SolarJetmanItem:
        data = item_table[name]
        return SolarJetmanItem(name, data.classification, item_name_to_id[name],
                               self.player, data.game_value)

    def generate_basic(self) -> None:
        # Fixed event: towing the assembled golden warpship home is the win.
        event_location = self.multiworld.get_location("Tow the Golden Warpship Home", self.player)
        event_location.place_locked_item(
            Item("Return to Earth", ItemClassification.progression, None, self.player))

        self.place_guarantees()

    def place_guarantees(self) -> None:
        """Anchor the items the one-way route relies on before the fill runs.

        The star map only moves forward: whatever a planet needs to launch
        its mothership (that planet's golden warpship piece plus its fuel
        cells) must be findable on that planet, because there is no coming
        back. Likewise the Planet 2 special warp and a Warp Piece for its
        middle section must sit at or before planet 2, and one Warp Piece
        belongs inside the section to ferry its loot back out -- the Archipelago
        equivalent of sj-rando's `planet2_guarantees`, extended to the global
        shuffle.
        """
        empty: Dict[str, List[SolarJetmanLocation]] = {}
        for name, data in location_table.items():
            empty.setdefault(data.region, []).append(
                self.multiworld.get_location(name, self.player))

        def take(count: int, *regions: str) -> List[SolarJetmanLocation]:
            candidates = [loc for region in regions for loc in empty[region]]
            chosen = self.random.sample(candidates, count)
            for region in regions:
                empty[region] = [loc for loc in empty[region] if loc not in chosen]
            return chosen

        def place(item_name: str, locations: List[SolarJetmanLocation]) -> None:
            for location in locations:
                for index, item in enumerate(self.multiworld.itempool):
                    if item.name == item_name:
                        self.multiworld.push_item(location, self.multiworld.itempool.pop(index), False)
                        break
                else:
                    raise RuntimeError(f"no {item_name} left in the item pool")

        # Middle-section slots count as planet 2 slots for the planet's own needs.
        planet_regions = {planet: [f"Planet {planet}"] for planet in range(1, 14)}
        planet_regions[2].append("Planet 2 Middle Section")

        # Pin the middle section's own items first so the planet 2 pins below
        # can never consume all five of its slots. The middle section's
        # entrance wants a Warp Piece in inventory, and planet 1 is the only
        # planet guaranteed to be visited before planet 2; a second piece
        # inside the section covers the return trip. The special warp can
        # never sit behind the section it opens.
        place("Warp Piece", take(1, "Planet 2 Middle Section"))
        place("Warp Piece", take(1, "Planet 1"))
        place("Planet 2 Special Warp", take(1, "Planet 1", "Planet 2"))

        for planet in range(1, 14):
            place("Golden Warpship Part", take(1, *planet_regions[planet]))
            place("Fuel", take(PLANET_FUEL_CELLS[planet], *planet_regions[planet]))

    def set_rules(self) -> None:
        set_rules(self)

    def generate_output(self, output_directory: str) -> None:
        try:
            rom_path = self.settings.rom_file
        except FileNotFoundError:
            rom_path = ""  # not configured; get_base_rom_bytes reports it
        try:
            base_rom = Rom.get_base_rom_bytes(rom_path)
        except FileNotFoundError:
            raise FileNotFoundError(
                "Solar Jetman: base ROM not found. Set `rom_file:` under "
                "`solar_jetman_options:` in your Archipelago settings to your own "
                "dump of the game."
            )

        placement: Dict[int, int] = {}
        for location in self.multiworld.get_filled_locations(self.player):
            if isinstance(location, SolarJetmanLocation) and location.offset is not None:
                placement[location.offset] = get_game_value(location.item)

        patched = Rom.create_patched_rom(
            base_rom,
            placement,
            mode=self.options.mode.current_key,
            rando_flags={
                "rocket": bool(self.options.rocket_rando.value),
                "astro": bool(self.options.astro_rando.value),
                "palette": bool(self.options.palette_rando.value),
                "fuel": bool(self.options.fuel_rando.value),
                "weapons": bool(self.options.weapon_rando.value),
                "gravity": bool(self.options.gravity_rando.value),
            },
            rng=random.Random(self.random.getrandbits(64)),
        )

        outfilebase = self.multiworld.seed_name + f"_P{self.player}"
        Rom.write_rom(patched, output_directory, outfilebase)

    def fill_slot_data(self) -> Dict[str, object]:
        return {
            "version": Rom.rando_version,
            "mode": self.options.mode.current_key,
            # offsets are static per ROM version; included so the client can
            # validate it is reading the right tables
            "item_offsets": {name: data.offset for name, data in location_table.items()},
        }
