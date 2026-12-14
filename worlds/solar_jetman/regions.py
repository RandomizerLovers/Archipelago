from BaseClasses import Entrance, Region

from .locations import SolarJetmanLocation, location_table

# The star map only moves forward: clearing a planet auto-launches you at the
# next planet in order, and the wormhole warps below skip ahead. Anything left
# on a planet you leave behind is gone for the rest of the run.
CHAIN_EDGES = [(planet, planet + 1) for planet in range(1, 12)] + [(13, 12)]

# One-way wormholes (Planet 12's finale is handled as the trip home below).
# Planet 13 is the secret world: reachable only via Planet 8, and it hands you
# to Planet 12 when cleared, so planets 9-11 and planet 13 can never both be
# visited in a single run.
WARP_EDGES = [
    (1, 7),
    (3, 5), (3, 6), (3, 7),
    (6, 9), (6, 10),
    (8, 13),
]


def create_regions(world) -> None:
    """Menu -> Planet 1 -> Planet 2 -> ... -> Planet 12 -> the warpship finale.

    Mothership fuel is a gameplay constraint, not a logical one, but each
    "Complete Planet" edge carries the planet-clearing rules (see rules.py).
    Planet 2's middle section is only reachable through the special warp.
    The trip home with the Golden Warpship needs the 12 pieces from the
    regular planets (the 13th piece on secret Planet 13 is a bonus).
    """
    multiworld, player = world.multiworld, world.player

    menu = Region("Menu", player, multiworld)
    multiworld.regions.append(menu)

    planets = {}
    for planet in range(1, 14):
        region = Region(f"Planet {planet}", player, multiworld)
        planets[planet] = region
        multiworld.regions.append(region)

    middle = Region("Planet 2 Middle Section", player, multiworld)
    multiworld.regions.append(middle)

    home = Region("Return to Earth", player, multiworld)
    multiworld.regions.append(home)

    def connect(source: Region, name: str, target: Region) -> None:
        entrance = Entrance(player, name, source)
        source.exits.append(entrance)
        entrance.connect(target)

    # The run always starts by launching for Planet 1.
    connect(menu, "Launch for Planet 1", planets[1])

    # Planet-to-planet progression, in one direction only.
    for source, target in CHAIN_EDGES:
        connect(planets[source], f"Complete Planet {source}", planets[target])
    for source, target in WARP_EDGES:
        connect(planets[source], f"Planet {source} Wormhole to Planet {target}", planets[target])

    # Planet 2 middle section: only the special warp opens it; the astro
    # warps inside lead back to the planet's main surface.
    connect(planets[2], "Take the Planet 2 Special Warp", middle)
    connect(middle, "Return to the Planet 2 Surface", planets[2])

    # Clearing Planet 12 delivers its final piece and starts the finale.
    connect(planets[12], "Launch for Earth", home)

    # Locations.
    for name, data in location_table.items():
        region = (middle if data.region == "Planet 2 Middle Section"
                  else planets[int(data.region.removeprefix("Planet "))])
        region.locations.append(
            SolarJetmanLocation(player, name, world.location_name_to_id[name], region, data.offset)
        )

    # Event location for the win condition.
    home.locations.append(SolarJetmanLocation(player, "Tow the Golden Warpship Home", None, home, None))
