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
* *Progression Logic*: the Shield is always findable on Planet 1, and the
  Star Chart and Booster on Planet 2's main surface — route anchors for the
  tougher trips (planet 2's middle section in particular).
* *Trap Percentage*: a share of the currency/score pickups become Pod Crash
  traps, which detonate your pod the moment you pick them up.
* *Game Mode*: `normal`, `reckless` (the final level's instant-death walls are
  disabled), `goldhunt` (motherships start fueled, fuel pickups become fuel
  tanks) or `lateral` (gravity pulls sideways).

## What is the goal?

Assemble the Golden Warpship and tow it home to Earth through the final level.
The ship needs its **12 regular pieces** — one is hidden on each of the twelve
regular planets; the secret Planet 13 holds a 13th piece as bonus loot.
Reaching Earth is the win condition.

## How does progression work?

The star map only moves forward. To leave a planet you clear it: deliver its
Golden Warpship Piece to the Mothership after refueling the Mothership with
enough fuel cells found on that planet. Clearing a planet auto-launches you at
the *next planet in numerical order*, and whatever you left behind is gone for
the rest of the run. A few one-way wormholes skip ahead (Planet 1 to 7;
Planet 3 to 5, 6 or 7; Planet 6 to 9 or 10; Planet 8 to the secret Planet 13,
which hands you to Planet 12 when cleared) — free to dive into, but skipping a
planet forever. Because the Planet 8 route bypasses planets 9-11, the only way
to collect all 12 ship pieces is the complete 1 → 12 run.

The generator keeps this solvable: every planet physically keeps its own
warpship piece and its vanilla fuel cells, and Planet 2's hidden middle
section (opened by its *Special Warp*) is always optional bonus loot — it
never holds anything you need to clear the planet or finish the game.

## What is a "check" in Solar Jetman?

Every physical item pickup in the game, named by the planet it sits on, e.g.
`Planet 7 Item 12`. The middle section of Planet 2 (only reachable once you
find the *Planet 2 Special Warp*) forms its own group of five checks.

## What "items" can you find in Solar Jetman?

* Golden Warpship Part (one per planet — the 12 regular planets' pieces are
  the goal items, Planet 13's is bonus)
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
