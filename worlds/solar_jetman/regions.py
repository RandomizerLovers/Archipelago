from BaseClasses import Region, Entrance

from .locations import SolarJetmanLocation, location_table


def create_regions(world) -> None:
    """Menu -> every planet (the star map is open from the start; mothership
    fuel is a gameplay constraint, not a logical one). Planet 2's middle
    section is only reachable through the special warp. The trip home with
    the golden warpship needs every piece."""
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

    # Star map warps (two-way: you can always warp back to the map).
    for planet in range(1, 14):
        entrance = Entrance(player, f"Warp to Planet {planet}", menu)
        menu.exits.append(entrance)
        entrance.connect(planets[planet])
        back = Entrance(player, f"Leave Planet {planet}", planets[planet])
        back.connect(menu)
        planets[planet].exits.append(back)

    # Planet 2 middle section: only the special warp opens it.
    middle_entrance = Entrance(player, "Take the Planet 2 Special Warp", planets[2])
    planets[2].exits.append(middle_entrance)
    middle_entrance.connect(middle)

    # The voyage home.
    home_entrance = Entrance(player, "Launch for Earth", menu)
    menu.exits.append(home_entrance)
    home_entrance.connect(home)

    # Locations.
    for name, data in location_table.items():
        region = (middle if data.region == "Planet 2 Middle Section"
                  else planets[int(data.region.removeprefix("Planet "))])
        region.locations.append(
            SolarJetmanLocation(player, name, world.location_name_to_id[name], region, data.offset)
        )

    # Event location for the win condition.
    home.locations.append(SolarJetmanLocation(player, "Tow the Golden Warpship Home", None, home, None))
