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

## Everyone else

- The game is by Genki, published in the USA by Crave Entertainment. This project is not
  affiliated with them.
- Built on the [AntStation Toolkit](https://github.com/AntAir267/AntStation). Its NOTICE lists
  the code it adapts and their licences.
