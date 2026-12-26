# Scripted pad routes (PS2_PAD_SCRIPT)

One line each, `FRAME:BUTTON[:FRAMES],...` (toolkit video.c, up to 64 steps). Run with
PS2_VCLOCK=1 (AntStation v0.4.5+) so presses land on the same screens every run and PC; then
`PS2_PAD_SCRIPT="$(cat routes/NAME.txt)"`; routes live here because work/ isn't copied to the
test PCs.

- newgame.txt: title -> Start -> CAR SHOP Class A -> BUY CAR (TYPE-ST205) -> buy -> NAME ENTRY
  (one letter, Start, Cross) -> NUMBER PLATE -> buy -> MODE SELECT (~5550) -> QUEST, Cross every
  150 VBLANKs from 2600 on.
- drive.txt: newgame.txt to the C1 start, then holds Cross (accelerate) from 7100 for 2400 VBLANKs.
- quickrace.txt (needs PS2_VCLOCK=1, AntStation v0.5.4+): newgame to MODE SELECT (~4000), Right (4050),
  Cross (4100) -> QUICK RACE,
  Cross through BASE / COURSE SELECT (C1) / SHIFT ASSIST, then holds Cross from 5400: countdown,
  the battle (SP gauges), result (DRAW: no steering), RESULT MENU, then
  the game's AUTO PILOT scene. It never chooses Replay.
- partsshop.txt (PS2_VCLOCK=1): newgame to MODE SELECT, QUEST (4100), GARAGE, Right x3 to PARTS SHOP,
  POWER UP TUNE, ENGINE: the level list is up by ~6100. Used to check TXR0_ALL_PARTS.
- save.txt, load.txt (tests/saveload.sh, on a throwaway card): newgame to the Quest garage, SYSTEM,
  SAVE GAME FILE, Yes (SAVE COMPLETE ~5400); then a new boot, QUEST, CONTINUE, the garage and out onto C1
  (~3300). The way through the SYSTEM menu follows PipeKnight's test route.
- quickrace_grid.txt: quickrace.txt without the throttle, for driving by PS2_VPADS (tests/enhance_frames.sh).
- battle_probe.txt: drive.txt plus taps of circle, triangle, r1, r2, l1, l2 (3 each, 300 apart) to find the
  headlight flash; found only a camera switch. Kept as the record.

## Wear physics check (tests/wearcheck.sh)

quickrace.txt with RAM dumps at VBLANK 5600-8500 (tests/race_ramdump.sh), then
`python3 tools/wearcheck.py ELF work/ramdump/ram_*.bin`. It finds the player car the way the game
does and checks grip, engine wear and the wear tier bit for bit against the game's formulas
(docs/wear.md, from Nichita's research), using the PS2 FPU's rounding (`--nearest` for IEEE, for
comparison). `--json` for machine output. Exit 0 pass, 1 a check failed, 2 bad input. Capture with
the TXR0_* switches off. Unit tests: `python3 -m unittest tests.test_wearcheck` from the top folder.

tests/route_frames.sh ROUTE FRAMES EVERY [ENV=VAL...] dumps PNG frames of a route to work/frames, for
writing new routes.
