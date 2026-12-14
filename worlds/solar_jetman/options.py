from dataclasses import dataclass

from Options import Choice, PerGameCommonOptions, Range, Toggle


class Mode(Choice):
    """Game mode applied on top of the Archipelago item placement.

    normal: vanilla rules
    reckless: last level's OHKO walls and collision fuel loss are disabled
    goldhunt: motherships start fueled; every fuel pickup becomes a fuel tank
    lateral: gravity pulls sideways, spring/bounce removed
    """
    display_name = "Game Mode"
    option_normal = 0
    option_reckless = 1
    option_goldhunt = 2
    option_lateral = 3
    default = 0


class RocketRando(Toggle):
    """Randomize the pod's top speed and acceleration curve."""
    display_name = "Rocket Physics Rando"


class AstroRando(Toggle):
    """Randomize the astronaut's speed, friction and jetpack power."""
    display_name = "Astronaut Physics Rando"


class PaletteRando(Toggle):
    """Randomize HUD and rocket colors."""
    display_name = "Palette Rando"


class FuelRando(Toggle):
    """Randomize fuel consumption, capacity and refill amounts."""
    display_name = "Fuel Economy Rando"


class WeaponRando(Toggle):
    """Randomize weapon crystal costs and warhead lifetime."""
    display_name = "Weapon Cost Rando"


class GravityRando(Toggle):
    """Randomize planet gravity (mild range, vanilla is -8)."""
    display_name = "Gravity Rando"


class ProgressionLogic(Toggle):
    """Keep the route-critical items where a careful route expects them: the
    Shield on Planet 1, and the Star Chart and Booster on Planet 2's main
    surface (never in its optional middle section).

    Regardless of this setting, Planet 2's hidden middle section is always
    optional: it never holds anything required to finish the game."""
    display_name = "Progression Logic"


class Traps(Range):
    """Percentage of the currency/score items replaced with Pod Crash traps.

    A Pod Crash item detonates your pod the moment you pick it up."""
    display_name = "Trap Percentage"
    default = 10
    range_start = 0
    range_end = 100


@dataclass
class SolarJetmanOptions(PerGameCommonOptions):
    mode: Mode
    rocket_rando: RocketRando
    astro_rando: AstroRando
    palette_rando: PaletteRando
    fuel_rando: FuelRando
    weapon_rando: WeaponRando
    gravity_rando: GravityRando
    progression_logic: ProgressionLogic
    traps: Traps
