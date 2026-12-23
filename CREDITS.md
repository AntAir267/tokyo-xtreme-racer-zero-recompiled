# Credits

## Nichita (Voccccc): the wear and parts research

**A big thank you to Nichita** ([Voccccc on GitHub](https://github.com/Voccccc)), whose
[Tokyo Xtreme Racer Zero wear research](https://github.com/Voccccc/txr-zero-wear-research)
worked out, from the game's own code and live memory reads, things nobody had written down
before:

- TXR0's **hidden tire and engine wear**: the formulas, the per-car tables, and the seven
  engine-wear tiers chosen by how far a car's torque is tuned past stock;
- how the **PARTS SHOP** decides which parts you may buy (boss-progress bytes, the per-category
  caps and the 3,000 km mileage bonus);
- where the game keeps the player's car, its session distance, odometers, days and money;
- the cheats built on all of that.

This port uses that work in several places:

- **docs/research/wear-and-parts.md** is Nichita's write-up, copied unchanged (CC0-1.0).
- **docs/wear.md** records what we checked against our own disassembly, decompile and race RAM
  dumps, and what the port does with it.
- **The opt-in switches** `TXR0_NO_TIRE_WEAR`, `TXR0_NO_ENGINE_WEAR` and `TXR0_ALL_PARTS` (see
  README) are Nichita's cheats rebuilt inside the recompiled code. They change the same
  instructions in the same way.
- **tools/wearcheck.py** uses Nichita's formulas as a test of our recompiled physics. It reads
  RAM from a scripted race and checks that the wear and grip values come out exactly as the
  real game computes them.
- **The names and comments** for those functions and fields in our notes come from the
  write-up.

Nichita's docs and cheats are dedicated to the public domain (CC0-1.0). Their scripts are
GPL-3.0, and this repository does not use or include them.

Nichita's write-up itself credits **Jahhoo**, whose Japanese
[playthrough article](https://jahhoo.ldblog.jp/archives/36430937.html) (2024) first noticed
that cars wear noticeably after about 30 km of driving in one in-game day.

## PipeKnight: the wide camera, the dashboard digits and the trigger pedals

**A big thank you to [PipeKnight](https://github.com/PipeKnight)**, whose own
[Tokyo Xtreme Racer Zero project](https://github.com/PipeKnight/tokyo-xtreme-racer-zero) brought the
game to Windows, Linux and macOS first. If you want to play it today, start there. Three things
here come from it:

- **The wide race camera** (`TXR0_WIDE`): how to find the game's camera in memory, which value
  widens it, and how to tell the 2D gauges from the 3D picture so they keep their shape.
- **Whole dashboard digits** (`TXR0_HUD`): why the speed and odometer digits lose their horizontal
  strokes, and how to recognise and fix exactly those sprites.
- **Trigger pedals** (`PADS_PEDALS`, in the AntStation Toolkit): the right and left triggers as a
  pressure-sensitive throttle and brake, with L2 and R2 moved to Back + bumper.

game/enhance.c is a port to C of its wide-camera and txrz-hud patches (commit 8250e21, v0.1.16),
used under the MIT licence: Copyright (c) 2026 PipeKnight, Samir Nuri and exoteric33. The licence text is in
LICENSES/LICENSE.pipeknight-txrz. PipeKnight's project is built on exoteric33's
[ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp), and credits the
[PCSX2 widescreen patch collection](https://github.com/PCSX2/pcsx2_patches) for background on the camera.

## tofuman0: the car and rival data, and Tokyo Xtreme Racer 2

**A big thank you to [tofuman0](https://github.com/tofuman0)** (Tofuman), who has taken this series
apart for years:

- the [TXR0 Car Data](https://github.com/tofuman0/TXR0-Car-Data) and
  [TXR0 Rival Data](https://github.com/tofuman0/TXR0-Rival-Data) editors mapped the game's 169 cars and
  400 rivals field by field. tools/gamedata.py and docs/game-data.md use their layouts and names; the
  reader is our own code;
- the [Tokyo Xtreme Racer 2 documentation](https://github.com/tofuman0/txr2-documentation), from
  their [native port of TXR2](https://github.com/tofuman0/TXR2-Port-Distribution), explained rules
  the two games share. It solved the doubled grip we had measured in TXR0 but couldn't explain.

## Everyone else

- The game is by Genki, published in the USA by Crave Entertainment. This project is not
  affiliated with them.
- Built on the [AntStation Toolkit](https://github.com/AntAir267/AntStation). Its NOTICE lists
  the code it adapts and their licences.
