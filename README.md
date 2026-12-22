# Tokyo Xtreme Racer Zero: Recompiled

**Parked, unfinished starter work.** The PS2's Tokyo Xtreme Racer Zero (USA), translated from its
original code into C and rebuilt as a native Linux program on the AntStation Toolkit. What works
today, tested with scripted input only:

- boots through the logo movies (played natively) to the title screen and the menus;
- the car shop and BUY CAR with the 3D car, name entry and number plates (the memory card is a
  folder; saving hasn't been tried);
- Quest mode: leaving the garage and driving on the C1 loop with the full HUD;
- Quick Race: a full battle against a rival (countdown, SP gauges, result, replay);
- sound and music, from the game's own sound driver.

Not maintained right now: contributions are welcome, but there is no support. Nobody has played
it with a real controller yet, the graphics are drawn by the CPU (it can be slow), there is no
options menu, and nothing is optimised.

None of the game is included. You need your own disc image of the game: USA, SLUS-20189.

## Thanks to Nichita

The game's hidden tire and engine wear, the parts-shop unlocks and the car's place in memory were
worked out by **Nichita ([Voccccc](https://github.com/Voccccc))** in their
[TXR Zero wear research](https://github.com/Voccccc/txr-zero-wear-research). This port uses that
work for its wear physics check, the optional switches below and its notes. The write-up is in
docs/research/, and what we checked is in docs/wear.md. See CREDITS.md. Thank you, Nichita!

## Optional switches (Nichita's cheats, built in)

All are off by default, so the game plays exactly as the original. Set any of them to `1`
before starting the game:

- `TXR0_NO_TIRE_WEAR=1`: tires keep their grip.
- `TXR0_NO_ENGINE_WEAR=1`: the engine keeps its power.
- `TXR0_ALL_PARTS=1`: the PARTS SHOP offers every category up to its top level. Your save's
  progress is not changed.

The wear switches affect every car in the race, rivals too, as the original cheats do.

## Building

See BUILDING.md: your own disc image, the AntStation Toolkit at its tag v0.11.0
(https://github.com/AntAir267/AntStation), clang, Python 3, SDL3, Vulkan and FFmpeg's libavcodec.
Linux on x86-64 only.

## How it works

The game's program (SLUS_201.89) is translated by AntStation's EE translator into C on your
computer, one C function per function of the original, and linked with AntStation's runtime: a
stand-in for the PS2's kernel, its I/O processor (the game's own sound modules run on an R3000
interpreter), DMA, the vector units (an interpreter) and the GS graphics chip (a software
rasteriser), presented through SDL3 and Vulkan. This repository holds only the game's part:
game/ (what the toolkit needs to know, the console output and movie player patches, and the
optional switches),
config/ (translator settings), routes/ (scripted pad routes for tests), tests/ (test scripts,
including the wear physics check), docs/ (the wear research and our checks) and tools/ (helpers for studying
the game with Ghidra, and wearcheck.py).

## Not affiliated

This is an unofficial fan project, not made or endorsed by Genki or Crave Entertainment. The game
and its names belong to their owners.

## Licence

This project's own code is public domain (LICENSE). It is built on the AntStation Toolkit (public
domain; its own NOTICE lists the code it adapts and their licences).
