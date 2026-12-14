from typing import Dict, List

from BaseClasses import Location

from .rando.items import PLANET2_MIDDLE_SECTION_OFFSETS, PLANET_OFFSETS

BASE_LOCATION_ID = 221_000_000


class SolarJetmanLocation(Location):
    game: str = "Solar Jetman"

    def __init__(self, player: int, name: str, code: int | None, parent, offset: int | None = None) -> None:
        super().__init__(player, name, code, parent)
        # ROM file offset of the planet item slot this location corresponds to.
        self.offset = offset


class LocationData:
    __slots__ = ("name", "offset", "region")

    def __init__(self, name: str, offset: int, region: str) -> None:
        self.name = name
        self.offset = offset
        self.region = region


def build_location_table() -> Dict[str, LocationData]:
    """One location per planet item slot, in planet order."""
    table: Dict[str, LocationData] = {}
    for planet in sorted(PLANET_OFFSETS, key=int):
        for index, offset in enumerate(PLANET_OFFSETS[planet]):
            region = ("Planet 2 Middle Section"
                      if planet == "2" and offset in PLANET2_MIDDLE_SECTION_OFFSETS
                      else f"Planet {planet}")
            table[f"Planet {planet} Item {index + 1}"] = LocationData(
                f"Planet {planet} Item {index + 1}", offset, region)
    return table


location_table: Dict[str, LocationData] = build_location_table()

location_name_to_id: Dict[str, int] = {
    name: BASE_LOCATION_ID + i for i, name in enumerate(location_table)
}
# The completion event location is intentionally absent: it can never hold
# a foreign item, so it needs no data-package id.

location_name_groups: Dict[str, List[str]] = {
    f"Planet {planet}": [name for name, data in location_table.items() if data.region == f"Planet {planet}"]
    for planet in sorted(PLANET_OFFSETS, key=int)
}
location_name_groups["Planet 2 Middle Section"] = [
    name for name, data in location_table.items() if data.region == "Planet 2 Middle Section"
]
