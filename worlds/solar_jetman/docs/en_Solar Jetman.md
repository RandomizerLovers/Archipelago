# Solar Jetman

Solar Jetman: Hunt for the Golden Warpship (NES). You fly a pod into 13 hostile
asteroid planets, exploring on foot and in flight, to salvage equipment and the
scattered pieces of the Golden Warpship. Fuel is your health bar, the pod and
the astronaut have different physics, and every planet is a maze of gravity,
darkness and hostile life.

## Where is the settings page?

The [player settings page](../player-settings) contains all options for this game.

## What does randomization do to this game?

Every item pickup slot on every planet is randomized: the game has 259 physical
item slots across the 13 planets (including the hidden middle section of
Planet 2), and each one now holds an Archipelago item. The set of pickups on a
planet otherwise behaves exactly like vanilla: crystals are still spent at the
weapons dealer, fuel still keeps you alive, and golden warpship pieces are
still physically carried piece by piece.

Optional extras, all off by default:

* *Rocket Physics Rando* and *Astronaut Physics Rando*: pod and astronaut
  speed/acceleration/friction/jetpack values are re-rolled.
* *Gravity Rando*: each planet's gravity is re-rolled in a mild range.
* *Fuel Economy Rando*, *Weapon Cost Rando*: fuel consumption/refill amounts
  and weapon crystal prices are re-rolled.
* *Palette Rando*: HUD and rocket colors are re-rolled.
* *Trap Percentage*: a share of the currency/score pickups become Pod Crash
  traps, which detonate your pod the moment you pick them up.
* *Game Mode*: `normal`, `reckless` (the final level's instant-death walls are
  disabled), `goldhunt` (motherships start fueled, fuel pickups become fuel
  tanks) or `lateral` (gravity pulls sideways).

## What is the goal?

Collect all 13 Golden Warpship Parts, then tow the assembled Golden Warpship
from the Mothership home to Earth through the final level. Reaching Earth is
the win condition.

## What is a "check" in Solar Jetman?

Every physical item pickup in the game, named by the planet it sits on, e.g.
`Planet 7 Item 12`. The middle section of Planet 2 (only reachable once you
find the *Planet 2 Special Warp*) forms its own group of five checks.

## What "items" can you find in Solar Jetman?

* Golden Warpship Part (13 of them — the goal items)
* Planet 2 Special Warp (opens Planet 2's middle section)
* Warp Piece (lets you ferry golden parts back to the Mothership)
* Fuel, Fuel Tank, Extra Life, Radio, Star Chart, Shield, Booster
* Crystal, Large Crystal, Points, Bonus Points, Minigame Cartridge (filler)
* Pod Crash (trap)

## Multiworld notes

Items from other games map onto the closest physical pickup (unknown items
become Fuel), so your pod always reacts to every check. Multiworld *play*
requires a client, which is not implemented yet: currently this world is
fully playable as a solo or preset game. See the setup guide.
