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
  the battle (SP gauges), result (DRAW: no steering), RESULT MENU, replay.
- battle_probe.txt: drive.txt plus taps of circle, triangle, r1, r2, l1, l2 (3 each, 300 apart) to find the
  headlight flash; found only a camera switch. Kept as the record.
