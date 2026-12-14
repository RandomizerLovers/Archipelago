# Solar Jetman Setup Guide

## What game do I need?

You need a clean dump of **Solar Jetman: Hunt for the Golden Warpship (USA)**
for the NES, in a `.nes` file. This world patches that dump directly; no
patching tool or header manipulation is needed.

## How do I provide the ROM?

### Archipelago Launcher

The first time you generate a Solar Jetman game, the launcher will ask you to
select your ROM. It is copied to the launcher's data folder as
`Solar Jetman - Hunt for the Golden Warpship (USA).nes` and reused afterwards.

### Host YAML (running from source / custom settings)

Add the path to your dump under `solar_jetman_options` in your host YAML:

```yaml
solar_jetman_options:
  rom_file: /path/to/Solar Jetman - Hunt for the Golden Warpship (USA).nes
```

If the ROM cannot be found, generation fails with an error telling you to set
this option.

## How do I generate a game?

Add "Solar Jetman" to your slot settings like any other game, configure your
per-game options, and generate a seed as usual. The output folder will contain
a fully playable patched ROM:

```
AP_<seed name>_P<n>.nes
```

along with the usual spoiler and metadata logs.

## How do I play the game?

Load the patched `.nes` file in any NES emulator. Solo and preset games need no
client: every pickup you collect is already part of your own game, and the
game is won by towing the Golden Warpship home to Earth.

To play comfortably, note that the pod can be restarted freely, that the Radio
item is what allows in-planet warping, and that the *Warp Piece* is needed to
carry golden warpship parts — those items are shuffled, so plan routes
accordingly.

## Multiworld status

Multiworld **play** is not available yet: a BizHawk client that reports pickups
and receives remote items is planned. Until it exists, keep Solar Jetman to
solo and preset games; generation of multiworld seeds including Solar Jetman
is not recommended.

## Where can I get help?

Ask in the Archipelago Discord (`#solar-jetman` channel if present, otherwise
`#game-help`), or open an issue on the `sj-rando`/Archipelago repositories.
