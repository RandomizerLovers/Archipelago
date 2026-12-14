from worlds.generic.Rules import set_rule


def set_rules(world) -> None:
    multiworld, player = world.multiworld, world.player

    # Planet 2's middle section: the special warp opens it. A Warp Piece must
    # be in inventory too: physically, it is what lets you ferry the golden
    # warpship piece back out of that section.
    set_rule(multiworld.get_entrance("Take the Planet 2 Special Warp", player),
             lambda state: state.has("Planet 2 Special Warp", player)
                           and state.has("Warp Piece", player))

    # The golden warpship only assembles with all 13 pieces; towing it home
    # across the final level is the game's victory condition.
    set_rule(multiworld.get_entrance("Launch for Earth", player),
             lambda state: state.has("Golden Warpship Part", player, 13))

    world.set_completion_rule(lambda state: state.has("Return to Earth", player))
