# Cars, rivals and how they drive

The two tables below were mapped by **tofuman0**, whose
[TXR0 Car Data](https://github.com/tofuman0/TXR0-Car-Data) and
[TXR0 Rival Data](https://github.com/tofuman0/TXR0-Rival-Data) editors name nearly every field. The
driving rules were found by comparing our decompile with tofuman0's
[Tokyo Xtreme Racer 2 documentation](https://github.com/tofuman0/txr2-documentation): the two games
share an engine. See CREDITS.md.

Read them from your own disc with `tools/gamedata.py ELF cars` or `rivals` (CSV, or `--json`).
`tests/test_gamedata.py` checks them. Everything here is for the US program, SLUS_201.89.

## The tables

| Table | Address | Record | Records |
| --- | --- | --- | --- |
| Cars | 0x2D8EA0 | 0x30C bytes | 169 (164 have a real price) |
| Rivals | 0x265810 | 0x94 bytes | 400, then a record whose first byte is 0xFF |

[verified: ELF bytes, and the game's own code steps through both with these sizes]

## Names we changed, and why

| Field | The editor's name | What it is | Evidence |
| --- | --- | --- | --- |
| car +0x270, +0x274 | Front Gravity, Tire Adhesion Front | the front and rear share of the weight | they add up to 1 in all 169 cars |
| car +0x40..0x247 | Power Graph | the torque curve | its peak is the car's torque figure in 166 of 169 |
| car +0x2C8, +0x2CC | Gear Length / Speed Multiplier | front and rear wheel diameter, metres | 0x15EAA0 divides speed by it times pi to get wheel speed; the AE86's 0.5776 m is a 185/60R14 tyre |
| car +0x2D8..0x2DE | Unknown | the four grip inputs: grip = input x 0.029838707 + 1.7 | the car set-up code before 0x15E910 |
| car +0x2E0, +0x2E2 | Unknown | the front and rear brake inputs: factor = input x 0.012096774 + 0.375 | the same function |
| rival +0x10 | Increment | the address of the driver's real name ("Rolling 1" has one) | all 400 point at a name |

The fields +0x278 and +0x27C (the editor's "Rear Gravity" and "Tire Adhesion Rear") aren't what those
names say either, given the first row; we don't know yet what they are.

## The computer drives with twice the grip

Every frame, a car's grip (all four wheels) and the value at car+0x30C are set to **twice** their base
values when the car's flags have any of 0xE0 (rivals, traffic) or 0x04 (the game is driving, such as a
rolling start). Only a car with none of the 0xE0 flags gets wear. [verified: decompile, the caller of
0x15E910]

This explains what docs/wear.md could only note: the player's grip reads 2x base early in a race.
tofuman0 describes the same rule, with the same flags, for Tokyo Xtreme Racer 2.

## The same in both games

[verified against our decompile] The wear rules (a floor of 1.7, rates over 10,000, the engine's over
30,000, 9% for a stock car), the grip and brake formulas, and the doubled grip all match TXR2's.

Leads from TXR2, not yet found in TXR0 [guess]: a rival's target speed rises 1.20-1.35x when it falls
behind and drops to 0.90x when it is ahead, by a table on the rival's priority (rubber-banding); the
CP award's factors; the drive-torque and yaw coefficients that parts change.
