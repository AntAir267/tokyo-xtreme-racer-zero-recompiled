# Tokyo Xtreme Racer Zero: Recompiled

> **We're now helping [PipeKnight's port](https://github.com/PipeKnight/tokyo-xtreme-racer-zero) instead.** It runs on
> Windows, Linux and Mac, has easy downloads and is much faster than this one. If you want to play the game, or help with it,
> please go there. This version is no longer being worked on. The code and notes stay here for anyone who finds them useful.

This is the PS2's Tokyo Xtreme Racer Zero (USA), translated from its original code into C and rebuilt as a
native Linux program on the AntStation Toolkit. It was never finished. What works, tested with scripted
input only:

- boots through the logo movies (played natively) to the title screen and the menus;
- the car shop and BUY CAR with the 3D car, name entry and number plates (the memory card is a
  folder);
- saving in the garage and continuing from it after a restart;
- Quest mode: leaving the garage and driving on the C1 loop with the full HUD;
- Quick Race: a full battle against a rival (countdown, SP gauges, result). The replay is untested;
- sound and music, from the game's own sound driver.

There is no support. Nobody has played it with a real controller, the graphics are drawn by the CPU (it can be slow), there is no
options menu, and nothing is optimised.

None of the game is included. You need your own disc image of the game: USA, SLUS-20189.

## Thanks to Nichita

The game's hidden tire and engine wear, the parts-shop unlocks and the car's place in memory were
worked out by **Nichita ([Voccccc](https://github.com/Voccccc))** in their
[TXR Zero wear research](https://github.com/Voccccc/txr-zero-wear-research). This port uses that
work for its wear physics check, the optional switches below and its notes. The write-up is in
docs/research/, and what we checked is in docs/wear.md. See CREDITS.md. Thank you, Nichita!

## Thanks to PipeKnight and tofuman0

The wide camera, the dashboard digit fix and the trigger pedals come from
**[PipeKnight](https://github.com/PipeKnight/tokyo-xtreme-racer-zero)**, whose port is the one to
play. The car and rival tables were mapped by
**[tofuman0](https://github.com/tofuman0)**, whose Tokyo Xtreme Racer 2 research also explained rules
the two games share (docs/game-data.md). See CREDITS.md. Thank you both!

## Picture and control switches (from PipeKnight's project)

All off by default:

- `TXR0_WIDE=16:9` (or `21:9`, any shape up to `32:9`, or `auto` for the window's): the race camera
  shows more to the left and right, and the gauges keep their shape. `PS2_WINDOW=1920x1080` sets the
  window, `PS2_FULLSCREEN=1` fills the screen.
- `TXR0_HUD=1`: the speed, odometer and small dashboard text keep all their strokes.
- `PADS_PEDALS=1`: the right trigger is the throttle and the left the brake, as hard as you pull
  them: the game counts a light press of the PS2's buttons as full, so the port spreads its range over
  the trigger's whole travel. L2 and R2 move to Back + LB / RB; a tap on Back is still Select.

## Optional switches (Nichita's cheats, built in)

All are off by default, so the game plays exactly as the original. Set any of them to `1`
before starting the game:

- `TXR0_NO_TIRE_WEAR=1`: tires keep their grip.
- `TXR0_NO_ENGINE_WEAR=1`: the engine keeps its power.
- `TXR0_ALL_PARTS=1`: the PARTS SHOP offers every category up to its top level. Your save's
  progress is not changed.

The wear switches affect every car in the race, rivals too, as the original cheats do.

## Building

See BUILDING.md: your own disc image, the AntStation Toolkit at its tag v0.15.0
(https://github.com/AntAir267/AntStation), clang, Python 3, SDL3, Vulkan and FFmpeg's libavcodec.
Linux on x86-64 only.

## How it works

The game's program (SLUS_201.89) is translated by AntStation's EE translator into C on your
computer, one C function per function of the original, and linked with AntStation's runtime: a
stand-in for the PS2's kernel, its I/O processor (the game's own sound modules run on an R3000
interpreter), DMA, the vector units (their programs are translated into C too) and the GS
graphics chip (drawn by the CPU, or by the graphics card with `PS2_GS=vk`, which is new and
experimental), presented through SDL3 and Vulkan. This repository holds only the game's part:
game/ (what the toolkit needs to know, the console output and movie player patches, and the
optional switches),
config/ (translator settings), routes/ (scripted pad routes for tests), tests/ (test scripts,
including the wear physics check), docs/ (the wear research and our checks) and tools/ (helpers for studying
the game with Ghidra, wearcheck.py, and gamedata.py, which reads the car and rival tables from
your own disc; docs/game-data.md).

## Not affiliated

This is an unofficial fan project, not made or endorsed by Genki or Crave Entertainment. The game
and its names belong to their owners.

## Licence

This project's own code is public domain (LICENSE). It is built on the AntStation Toolkit (public
domain; its own NOTICE lists the code it adapts and their licences).
