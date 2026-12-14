"""ROM output for the Archipelago world: drives the vendored sj-rando library.

The vendored copy lives in `worlds/solar_jetman/rando/` and must stay in sync
with https://github.com/akerasi/SJ-rando (sj_rando package).
"""

from __future__ import annotations

import logging
import os
import random
from typing import Dict, Optional

from .rando.patcher import Patcher, __version__ as rando_version
from .rando.rom import ROMImage, md5, verify_vanilla

logger = logging.getLogger(__name__)

_base_rom_bytes: Optional[bytes] = None


def set_base_rom_bytes(data: bytes) -> None:
    """Inject a base ROM (tests/CLI override). Size-checked but not hash-checked:
    real dumps go through get_base_rom_bytes, which enforces KNOWN_ROM_HASHES."""
    global _base_rom_bytes
    ROMImage(data)  # enforces MIN_ROM_SIZE
    _base_rom_bytes = data


def get_base_rom_bytes(rom_path: str) -> bytes:
    """Load the user-configured vanilla ROM, cached across worlds."""
    global _base_rom_bytes
    if _base_rom_bytes is None:
        if not rom_path or not os.path.exists(rom_path):
            raise FileNotFoundError(rom_path or "no rom_file configured in settings")
        with open(rom_path, "rb") as rom_file:
            data = rom_file.read()
        verify_vanilla(data)
        if data[:4] != b"NES\x1a":
            raise ROMNotSuitable(f"{rom_path} is not a .nes file")
        if md5(data) not in _known_hashes().values():
            logger.warning("Solar Jetman base ROM has an unknown md5 (%s); "
                           "register it in rando/constants.py KNOWN_ROM_HASHES",
                           md5(data))
        _base_rom_bytes = data
    return _base_rom_bytes


def _known_hashes() -> Dict[str, str]:
    from .rando import constants
    return constants.KNOWN_ROM_HASHES


class ROMNotSuitable(Exception):
    """The provided base ROM cannot be patched."""


def create_patched_rom(base_rom: bytes, placement: Dict[int, int], mode: str,
                       rando_flags: Dict[str, bool], rng: random.Random) -> bytes:
    """Apply base patches, physics randos, the AP item placement and the mode.

    :param placement: ROM offset -> in-game item value for every item slot.
    :param rando_flags: which physics/cosmetic randos to apply.
    :param rng: seeded random instance so output is deterministic per seed.
    """
    from .rando.options import Settings

    image = ROMImage(base_rom)
    patcher = Patcher(image, rng)

    patcher.apply_base_patches()

    settings = Settings(
        mode=mode,
        astro=rando_flags.get("astro", False),
        rocket=rando_flags.get("rocket", False),
        palette=rando_flags.get("palette", False),
        fuel=rando_flags.get("fuel", False),
        weapons=rando_flags.get("weapons", False),
        gravity=rando_flags.get("gravity", False),
    )
    patcher.apply_option_randomizers(settings)
    patcher.apply_item_placement(placement)
    patcher.apply_mode(mode)
    if mode == "goldhunt":
        # In goldhunt every plain fuel pickup becomes a full fuel tank, to
        # match the standalone randomizer's mode (item identity is only
        # cosmetic here: AP still tracks the underlying item in the spoiler).
        patcher.convert_fuel_to_fueltanks(placement)

    return image.bytes()


def write_rom(rom_bytes: bytes, output_directory: str, outfilebase: str) -> str:
    out_path = os.path.join(output_directory, f"AP_{outfilebase}.nes")
    with open(out_path, "wb") as out_file:
        out_file.write(rom_bytes)
    return out_path
