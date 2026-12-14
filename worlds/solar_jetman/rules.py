from worlds.generic.Rules import set_rule

from .items import PLANET_FUEL_CELLS


def set_rules(world) -> None:
    multiworld, player = world.multiworld, world.player

    # Clearing a planet: refuel the mothership with fuel cells found on the
    # planet, then deliver that planet's golden warpship piece; the game then
    # auto-launches you at the next planet in order. The generator pre-places
    # each planet's part and at least its vanilla fuel cell count back onto
    # that same planet (see __init__.generate_basic), so these rules are
    # always satisfiable with items physically present on the planet.
    for source, _target in [(p, p + 1) for p in range(1, 12)] + [(13, 12)]:
        set_rule(multiworld.get_entrance(f"Complete Planet {source}", player),
                 lambda state, need=PLANET_FUEL_CELLS[source]:
                 state.has("Fuel", player, need)
                 and state.has("Golden Warpship Part", player, 1))

    # The wormhole shortcuts need nothing (you can dive in empty-handed,
    # skipping whatever is left on the bypassed planets forever), and
    # "Return to the Planet 2 Surface" is a plain astro warp.

    # Planet 2's middle section: only the special warp opens it, and it is
    # pure optional bonus content - the generator keeps every required item
    # (the planet's part, its fuel cells, the special warp itself) on the
    # planet's surface, so nothing inside is ever needed to finish the game.
    set_rule(multiworld.get_entrance("Take the Planet 2 Special Warp", player),
             lambda state: state.has("Planet 2 Special Warp", player))

    # The Golden Warpship tows home only fully assembled: 12 pieces, one from
    # each regular planet. Since warps skip planets forever and Planet 13's
    # route bypasses planets 9-11, collecting all 12 forces the complete
    # 1 -> 12 run; the 13th piece on secret Planet 13 is bonus loot.
    set_rule(multiworld.get_entrance("Launch for Earth", player),
             lambda state: state.has("Fuel", player, PLANET_FUEL_CELLS[12])
                           and state.has("Golden Warpship Part", player, 12))

    world.set_completion_rule(lambda state: state.has("Return to Earth", player))
