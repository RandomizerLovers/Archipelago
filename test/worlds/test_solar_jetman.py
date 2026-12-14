"""Tests for the Solar Jetman world. Run with:

    python -m pytest test/worlds/test_solar_jetman.py
"""

import os
import tempfile

from BaseClasses import CollectionState
from test.bases import WorldTestBase

from worlds.solar_jetman import Rom
from worlds.solar_jetman.items import get_game_value, PLANET_FUEL_CELLS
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
        unfilled = [location for location in self.multiworld.get_locations(self.player)
                    if location.address is not None and location.item is None]
        self.assertEqual(len(self.multiworld.itempool), len(unfilled),
                         "every still-empty item slot needs exactly one pool item")

    def test_planet_clearing_guarantees(self):
        """The one-way route only works if each planet keeps what it needs."""
        for planet in range(1, 14):
            names = list(location_name_groups[f"Planet {planet}"])
            items = [self.multiworld.get_location(name, self.player).item for name in names]
            parts = sum(1 for item in items if item and item.name == "Golden Warpship Part")
            cells = sum(1 for item in items if item and item.name == "Fuel")
            self.assertEqual(parts, 1, f"planet {planet} must keep its warpship part")
            self.assertGreaterEqual(cells, PLANET_FUEL_CELLS[planet],
                                    f"planet {planet} must keep {PLANET_FUEL_CELLS[planet]} fuel cells")

        special = next(location for location in self.multiworld.get_locations(self.player)
                       if location.item and location.item.name == "Planet 2 Special Warp")
        self.assertNotIn(special.name, location_name_groups["Planet 2 Middle Section"],
                         "the special warp cannot sit behind the section it opens")
        self.assertTrue(special.name.startswith(("Planet 1 Item", "Planet 2 Item")))

    def collect_planet_clear(self, state: CollectionState, planet: int,
                             part: bool = True, fuel: bool = True) -> None:
        """Collect the part and/or fuel cells that generate_basic pins to
        `planet`, so the state can clear it and reach the next planet."""
        names = list(location_name_groups[f"Planet {planet}"])
        if planet == 2:
            names += location_name_groups["Planet 2 Middle Section"]
        parts = cells = 0
        for name in names:
            location = self.multiworld.get_location(name, self.player)
            if location.item is None:
                continue
            if part and location.item.name == "Golden Warpship Part" and parts < 1:
                state.collect(location.item, True, location)
                parts += 1
            elif fuel and location.item.name == "Fuel" and cells < PLANET_FUEL_CELLS[planet]:
                state.collect(location.item, True, location)
                cells += 1

    def test_planet_chain_is_gated_by_part_and_fuel(self):
        state = CollectionState(self.multiworld)
        # The run starts at planet 1, and nothing past it is open yet.
        self.assertTrue(state.can_reach("Planet 1", "Region", self.player))
        self.assertFalse(state.can_reach("Planet 2", "Region", self.player))

        # Planet 1's pinned part alone is not enough...
        self.collect_planet_clear(state, 1, fuel=False)
        self.assertFalse(state.can_reach("Planet 2", "Region", self.player))

        # ...the mothership also needs this planet's fuel cells.
        self.collect_planet_clear(state, 1, part=False)
        self.assertTrue(state.can_reach("Planet 2", "Region", self.player))
        self.assertFalse(state.can_reach("Planet 3", "Region", self.player))

    def test_wormholes_are_free_but_forward_only(self):
        state = CollectionState(self.multiworld)
        # The planet 1 wormhole to planet 7 needs nothing...
        self.assertTrue(state.can_reach("Planet 7", "Region", self.player))
        # ...but there is no warp that skips the other direction, and every
        # other planet sits behind a planet-clearing edge.
        self.assertFalse(state.can_reach("Planet 13", "Region", self.player))
        self.assertFalse(state.can_reach("Planet 9", "Region", self.player))

    def test_completion_needs_the_assembled_ship(self):
        from Fill import distribute_items_restrictive
        distribute_items_restrictive(self.multiworld)

        part_locations = [location for location in self.multiworld.get_locations(self.player)
                          if location.item and location.item.name == "Golden Warpship Part"]
        self.assertEqual(len(part_locations), 13, "one part per planet, 13th on secret planet 13")

        # The ship needs the 12 regular planets' parts: with two parts left
        # unclaimed the finale is locked, taking one of them tips it open.
        skipped = part_locations[-2:]
        locations = [location for location in self.multiworld.get_locations(self.player)
                     if location not in skipped]
        state = CollectionState(self.multiworld)
        state.sweep_for_advancements(locations)
        self.assertFalse(self.multiworld.has_beaten_game(state, self.player),
                         "victory with only 11 golden warpship parts")
        state.collect(skipped[0].item, True, skipped[0])
        state.sweep_for_advancements(locations)  # the tow-the-warpship event unlocks
        self.assertTrue(self.multiworld.has_beaten_game(state, self.player),
                        "victory with the 12 required golden warpship parts")

    def test_planet2_middle_section_is_optional_bonus(self):
        """The middle section opens on the special warp alone - no warp piece
        is required - and never holds anything the route needs."""
        middle_locations = location_name_groups["Planet 2 Middle Section"]
        self.assertEqual(len(middle_locations), 5)

        state = CollectionState(self.multiworld)
        self.collect_planet_clear(state, 1)  # open the way to planet 2
        self.assertTrue(state.can_reach("Planet 2", "Region", self.player))
        self.assertFalse(state.can_reach("Planet 2 Middle Section", "Region", self.player))

        special = next(location for location in self.multiworld.get_locations(self.player)
                       if location.item and location.item.name == "Planet 2 Special Warp")
        state.collect(special.item, True, special)
        self.assertTrue(state.can_reach("Planet 2 Middle Section", "Region", self.player))
        for name in middle_locations:
            self.assertTrue(state.can_reach(name, "Location", self.player))

        from Fill import distribute_items_restrictive
        distribute_items_restrictive(self.multiworld)
        required = {"Golden Warpship Part", "Fuel", "Planet 2 Special Warp"}
        for name in middle_locations:
            item = self.multiworld.get_location(name, self.player).item
            self.assertNotIn(item.name, required, f"{name} holds required item {item.name}")


class TestSolarJetmanProgressionLogic(WorldTestBase):
    """Route anchors on: shield on planet 1, star chart + booster on planet 2."""
    game = "Solar Jetman"
    options = {"progression_logic": True}

    def test_progression_logic_anchors(self):
        planet1 = [self.multiworld.get_location(name, self.player).item
                   for name in location_name_groups["Planet 1"]]
        self.assertTrue(any(item and item.name == "Shield" for item in planet1),
                        "planet 1 keeps a shield")
        planet2 = [self.multiworld.get_location(name, self.player).item
                   for name in location_name_groups["Planet 2"]]
        names = [item.name for item in planet2 if item]
        self.assertIn("Star Chart", names, "the star chart waits on planet 2's surface")
        self.assertIn("Booster", names, "the booster waits on planet 2's surface")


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
        "progression_logic": True,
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
