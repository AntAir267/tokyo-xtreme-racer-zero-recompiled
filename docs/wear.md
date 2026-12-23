# Wear, parts and the car: what this port uses from Nichita's research

All of this rests on **Nichita's (Voccccc) research**, which is in
[research/wear-and-parts.md](research/wear-and-parts.md) (original:
https://github.com/Voccccc/txr-zero-wear-research, CC0). Read that first. This page only records
what we checked against our own evidence and what the port does with it. See CREDITS.md.

## What we checked (2026-12-21)

Our evidence:

- our disassembly and Ghidra decompile of SLUS_201.89;
- the ELF's data tables;
- RAM dumps from the recompiled game during the Quick Race route, deterministic clock, stock
  Class A car (model 83).

An independent check of the write-up, line by line, was done by Codex. Claude re-checked the
points below.

- **Patch sites** [verified: disassembly]. All 26 cheat words sit where the write-up says: the
  ten lui/ori words for 30000.0f and 4 × 10000.0f in 0x15E910, and the 16 `lbu a0,n(s0)` loads
  in 0x212600 (s0 = 0x37FD64). None is in a branch delay slot.
- **Tables** [verified: ELF bytes]:
  - tire-rate table 0x277EB0 (5 × 7);
  - tier thresholds 0x3758D8 (100/110/125/140/160/180/0xFF);
  - tier values 0x3758E0 ("[YUSOMG");
  - stock torque in the model table, 0x2D8EA0 + model × 0x30C + 0x3C (6.1 .. 125.0, model 29 =
    36.0, 82 = 16.0, 0 = 13.4).
- **The player car** [verified: RAM dumps]:
  - It sits at 0x742380 in our build too, the same address Nichita read in PCSX2.
  - It is found the way the game finds it: the list at 0x375D3C, then the node's +0x24 (decompile
    of 0x161820 → 0x15A050 → 0x159FF0).
  - The model number is the halfword at 0x375C0C.
- **The formulas, bit for bit** [verified: tools/wearcheck.py on 7 dumps, VBLANK 5600-8500].
  These match the recompiled game's RAM exactly, with the PS2 FPU's rounding:
  - grip = max(1.7, base − rate × dist / 10000) on all four wheels;
  - engine wear = maxWear × dist / 30000;
  - maxWear = the torque-ratio tier (0.09 for this stock car).

  The game updates wear before it advances the distance counter in the same frame. A dump
  therefore shows the counter 0-1 m ahead of the distance the wear was computed from. Grip reads
  2× base early in the race, as the write-up says (here until somewhere between 230 and 285 m). The reason: the game doubles
  grip while it drives the car itself (docs/game-data.md).
  With IEEE round-to-nearest instead, 3 of the 7 dumps fail, so the check really does test the
  port's float handling.

## One addition to the write-up

**The tire-wear rate is chosen by the torque tier as well as by the tires** [verified: decompile
of 0x15E210]. The rate per wheel is `table[0x277EB0 + row × 7 + tier] × 0.925 / 31`:

- The **column is the same torque-ratio tier** that picks maxWear for the engine. A heavily tuned
  engine therefore wears the tires faster too.
- The **row** per wheel is `clamp((a − b + 7) >> 3, 0, 4)`, from two pairs of values returned by
  0x24C770 for the car's model (car+0x7EE). One pair is with the car's own settings, the other
  with none [guess: tire/grip grades front and rear].

The write-up labels the table "chassis layout × tire class". Nichita's own numbers still hold,
since their test cars were all in tier 6 or tier 0. Codex's check also noted that the rpm and
torque-curve fields the write-up lists as car+0x44 / +0x48 are spec-block offsets: in the car
they are car+0x6C / +0x70, since the spec block is copied to car+0x28.

## What the port does with it

- **Wear physics check**: `tests/wearcheck.sh` runs the Quick Race route with RAM dumps and checks
  them with `tools/wearcheck.py`. This tests the recompiled driving physics against the real
  game's formulas, which is stronger than matching frame pictures. Run it with the switches off.
- **Opt-in switches**, off by default, so the game plays exactly as the original unless you turn
  one on. Each one is Nichita's cheat, made in the recompiled code instead of in RAM (patching
  RAM does nothing in a recompilation). The C runs after the same instructions and gives the
  same register values (config/patches.py PATCH_AFTER, game/hooks.c):
  - `TXR0_NO_TIRE_WEAR=1`: the four 10000.0f tire divisors become 1e9f.
  - `TXR0_NO_ENGINE_WEAR=1`: the 30000.0f engine divisor and clamp become 1e9f.
  - `TXR0_ALL_PARTS=1`: each shop progress load reads 0xFF, so the shop's own clamp gives every
    category its cap. The saved progress bytes are never written, since the write-up shows that
    breaks the save's check. [verified: routes/partsshop.txt on a new save, ENGINE offers levels
    1-3 with the switch off and 1-7 (the cap) with it on; the switch logs only when the shop opens]
- **Names**: the functions and fields above keep the write-up's meanings in our notes:
  - 0x15E210 wear setup, 0x15E910 wear update, 0x182D60 distance step, 0x212600 parts-shop caps;
  - car+0x7E8 session metres, +0x3B4 / +0x3B8 engine wear and its cap, +0x394.. base grip,
    +0x3A4.. rate, +0x334.. live grip;
  - 0x37FD64.. progress bytes, 0x37DC60 odometer.
