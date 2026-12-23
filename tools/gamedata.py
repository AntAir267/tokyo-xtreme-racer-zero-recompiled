#!/usr/bin/env python3
"""Read TXR0's car and rival tables from your own SLUS_201.89 (US disc).

Usage: tools/gamedata.py ELF cars|rivals [--json]

The two record layouts and their field names are tofuman0's, from the TXR0 Car Data and TXR0 Rival
Data editors (https://github.com/tofuman0/TXR0-Car-Data, https://github.com/tofuman0/TXR0-Rival-Data).
This reader is our own; docs/game-data.md says what we checked and which names we changed."""
import csv, json, struct, sys

CAR_TABLE, CAR_SIZE = 0x2D8EA0, 0x30C
RIVAL_TABLE, RIVAL_SIZE = 0x265810, 0x94

# (name, struct code, count); "s" is text of that many bytes
# Offsets in the names of unknown fields are from the record's start.
CAR = [("flags", "B", 1), ("unknown_001", "B", 1), ("drag", "B", 1), ("unknown_003", "B", 1), ("drive_type", "B", 1),
       ("unknown_005", "B", 1), ("class", "B", 1), ("shop_table", "B", 1), ("name", "s", 12), ("gear_ratio", "f", 6),
       ("final_drive", "f", 1), ("engine_type", "B", 1), ("cylinders", "B", 1), ("displacement", "H", 1), ("bhp", "f", 1),
       ("bhp_rpm", "H", 2), ("torque", "f", 1), ("torque_rpm", "H", 2), ("rpm_limit", "H", 1), ("rpm_idle", "H", 1),
       ("torque_curve", "f", 130), ("length", "f", 1), ("width", "f", 1), ("height", "f", 1), ("wheelbase", "f", 1),
       ("front_wheel_offset", "f", 1), ("rear_wheel_offset", "f", 1), ("unknown_268", "f", 1), ("weight", "f", 1),
       ("weight_front", "f", 1), ("weight_rear", "f", 1), ("unknown_278", "f", 1), ("unknown_27c", "f", 1),
       ("unknown_280", "f", 10), ("unknown_2a8", "i", 3), ("unknown_2b4", "f", 2), ("unknown_2bc", "H", 2),
       ("unknown_2c0", "f", 2), ("wheel_diameter_front", "f", 1), ("wheel_diameter_rear", "f", 1), ("front_downforce", "f", 1),
       ("rear_downforce", "f", 1), ("grip_inputs", "H", 4), ("brake_inputs", "H", 2), ("steering_response", "f", 1), ("weight_transfer_front", "f", 1),
       ("weight_transfer_rear", "f", 1), ("unknown_2f0", "H", 2), ("unknown_2f4", "f", 3), ("unknown_300", "H", 2),
       ("price", "H", 1), ("engine_position", "B", 1), ("drivetrain_flag", "B", 1), ("unknown_308", "B", 4)]
RIVAL = [("team_member", "h", 1), ("appear_flag", "h", 1), ("car", "h", 1), ("team", "h", 1), ("battle_requirement", "h", 1),
         ("unknown_0a", "h", 1), ("flag", "h", 1), ("unknown_0e", "h", 1), ("driver_name_at", "I", 1), ("name_1", "s", 17),
         ("name_2", "s", 17), ("rival_type", "h", 1), ("area", "h", 1), ("flags", "B", 10), ("sticker", "h", 1)] + \
        [(n, "B", 1) for n in ("fender front_bumper bonnet mirrors side_skirts rear_bumper wing grill lights wheels_a "
                               "wheel_colour_1 wheel_colour_2").split()] + [("unknown_52", "B", 2)] + \
        [(n, "B", 1) for n in "engine exhaust transmission differential tyres brakes suspension body".split()] + \
        [(n, "b", 1) for n in ("handling acceleration braking brake_balance spring_front spring_rear damper_front "
                               "damper_rear").split()] + \
        [("gear_ratio", "b", 6), ("final_drive", "b", 1), ("height_front", "b", 1), ("height_rear", "b", 1),
         ("unknown_6d", "B", 1), ("wheels", "B", 1), ("unknown_6f", "B", 1), ("colour_1", "f", 3), ("colour_2", "f", 3),
         ("unknown_88", "B", 12)]


def size_of(fields):
    return sum(n if c == "s" else n * struct.calcsize("<" + c) for _, c, n in fields)


def decode(data, fields):
    out, at = {}, 0
    for name, code, n in fields:
        if code == "s":
            out[name] = data[at:at + n].split(b"\0")[0].decode("shift_jis", "replace"); at += n
            continue
        v = struct.unpack_from("<%d%s" % (n, code), data, at); at += n * struct.calcsize("<" + code)
        out[name] = v[0] if n == 1 else list(v)
    return out


def reader(elf):
    """virtual address -> bytes, from the ELF's own program headers"""
    if elf[:4] != b"\x7fELF":
        sys.exit("not an ELF file")
    phoff, = struct.unpack_from("<I", elf, 0x1C)
    phsize, phnum = struct.unpack_from("<2H", elf, 0x2A)
    segs = [struct.unpack_from("<5I", elf, phoff + i * phsize) for i in range(phnum)]

    def read(va, n):
        for kind, off, base, _, filesz in segs:
            if kind == 1 and base <= va and va + n <= base + filesz:
                return elf[off + va - base:off + va - base + n]
        return b""
    return read


assert size_of(CAR) == CAR_SIZE and size_of(RIVAL) == RIVAL_SIZE


def text(s):
    return bool(s) and all(c.isprintable() and c != "\ufffd" for c in s)


def table(elf, kind):
    read, rows = reader(elf), []
    base, size = (CAR_TABLE, CAR_SIZE) if kind == "cars" else (RIVAL_TABLE, RIVAL_SIZE)
    while True:
        rec = read(base + len(rows) * size, size)
        if len(rec) < size:
            break
        row = decode(rec, CAR if kind == "cars" else RIVAL)
        if kind == "cars":
            if not (text(row["name"]) and 100 < row["weight"] < 5000 and row["torque"] > 0):
                break
        elif rec[0] == 0xFF:            # the end mark the game itself looks for
            break
        if kind == "rivals":
            row["driver_name"] = read(row["driver_name_at"], 32).split(b"\0")[0].decode("shift_jis", "replace")
        rows.append({"index": len(rows), **row})
    return rows


def main(argv):
    if len(argv) < 3 or argv[2] not in ("cars", "rivals"):
        sys.exit(__doc__)
    with open(argv[1], "rb") as f:
        rows = table(f.read(), argv[2])
    if not rows:
        sys.exit("no %s table where the US disc has it: is this SLUS_201.89?" % argv[2])
    if "--json" in argv:
        json.dump(rows, sys.stdout, indent=1, ensure_ascii=False)
        return
    w = csv.writer(sys.stdout)
    w.writerow(rows[0])
    for r in rows:
        w.writerow([" ".join("%g" % x for x in v) if isinstance(v, list) else v for v in r.values()])


if __name__ == "__main__":
    main(sys.argv)
