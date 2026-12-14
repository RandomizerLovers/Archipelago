"""Tests for the Solar Jetman world. Run with:

    python -m pytest test/worlds/test_solar_jetman.py
"""

import os
import tempfile

from BaseClasses import CollectionState
from test.bases import WorldTestBase

from worlds.solar_jetman import Rom
from worlds.solar_jetman.items import get_game_value
from worlds.solar_jetman.locations import location_name_groups, SolarJetmanLocation
from worlds.solar_jetman.rando import constants as rando_constants
from worlds.solar_jetman.rando.items import ItemValue, PLANET_OFFSETS, VANILLA_PLANET_ITEMS


def synthetic_vanilla_rom() -> bytes:
    """A stand-in for a real dump: correct size + real item tables. Good enough
    to exercise patching; the real ROM only matters for byte-exact QA."""
    data = bytearray(rando_constants.MIN_ROM_SIZE)
    data[:16] = b"NES\x1a" + bytes([4, 2, 0, 0]) + bytes(8)
    for planet, offsets in PLANET_OFFSETS.items():
        for offset, value in zip(offsets, VANILLA_PLANET_ITEMS[planet]):
            data[offset] = int(value)
    return bytes(data)


class TestSolarJetman(WorldTestBase):
    """Default-options game: fill + reachability come from the base tests."""
    game = "Solar Jetman"

    def test_item_pool_matches_location_count(self):
        fillable_locations = [location for location in self.multiworld.get_locations(self.player)
                              if location.address is not None]
        self.assertEqual(len(self.multiworld.itempool), len(fillable_locations),
                         "every item slot needs exactly one item")

    def test_completion_needs_all_warpship_parts(self):
        from Fill import distribute_items_restrictive
        distribute_items_restrictive(self.multiworld)

        skipped_part = next(location for location in self.multiworld.get_locations(self.player)
                            if location.item and location.item.name == "Golden Warpship Part")
        # Sweep collects items by logic sphere; the win event needs 13 parts,
        # so with one part unclaimed the event location stays locked.
        locations = [location for location in self.multiworld.get_locations(self.player)
                     if location is not skipped_part]
        state = CollectionState(self.multiworld)
        state.sweep_for_advancements(locations)
        self.assertFalse(self.multiworld.has_beaten_game(state, self.player),
                         "victory without all 13 golden warpship parts")
        state.collect(skipped_part.item, True, skipped_part)
        state.sweep_for_advancements(locations)  # the tow-the-warpship event unlocks
        self.assertTrue(self.multiworld.has_beaten_game(state, self.player),
                        "victory with all 13 golden warpship parts")

    def test_planet2_middle_section_gating(self):
        middle_locations = location_name_groups["Planet 2 Middle Section"]
        self.assertEqual(len(middle_locations), 5)
        self.assertAccessDependency(list(middle_locations),
                                    [["Planet 2 Special Warp", "Warp Piece"]])


class TestSolarJetmanAllOptions(WorldTestBase):
    """Every mode/randomizer/trap option on at their extreme values."""
    game = "Solar Jetman"
    options = {
        "mode": "goldhunt",
        "rocket_rando": True,
        "astro_rando": True,
        "palette_rando": True,
        "fuel_rando": True,
        "weapon_rando": True,
        "gravity_rando": True,
        "traps": 100,
    }

    def test_rom_output_matches_placement(self):
        from Fill import distribute_items_restrictive
        distribute_items_restrictive(self.multiworld)

        Rom.set_base_rom_bytes(synthetic_vanilla_rom())
        with tempfile.TemporaryDirectory() as output_directory:
            self.world.generate_output(output_directory)
            files = os.listdir(output_directory)
            self.assertEqual(len(files), 1)
            self.assertTrue(files[0].endswith(".nes"))
            with open(os.path.join(output_directory, files[0]), "rb") as rom_file:
                patched = rom_file.read()

        self.assertEqual(patched[:4], b"NES\x1a")
        self.assertEqual(len(patched), rando_constants.MIN_ROM_SIZE)

        goldhunt = self.world.options.mode.current_key == "goldhunt"
        for location in self.multiworld.get_locations(self.player):
            if not isinstance(location, SolarJetmanLocation) or location.offset is None:
                continue
            expected = get_game_value(location.item)
            if goldhunt and expected == ItemValue.FUEL:
                expected = ItemValue.FUEL_TANK  # goldhunt upgrades fuel pickups
            self.assertEqual(patched[location.offset], int(expected),
                             f"slot {location.name} not patched with {location.item.name}")

        # base patches must be in the output: the speed-clamp routines are NOPed
        for (start, end), value in rando_constants.BASE_PATCH_DISABLE_MAX4.items():
            self.assertEqual(set(patched[start:end + 1]), {value},
                             f"base patch missing at {hex(start)}-{hex(end)}")
        self.assertEqual(patched[rando_constants.LASTLEVEL_ROCK_DAMAGE], 0x20)
