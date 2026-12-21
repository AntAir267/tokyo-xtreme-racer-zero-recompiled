#!/usr/bin/env python3
"""Check stock wear formulas in flat SLUS-20189 EE RAM snapshots."""

import argparse
import json
import math
from pathlib import Path
import struct

RAM_SIZE = 32 * 1024 * 1024
ELF_BIAS = 0xFFF80
SPEC_SIZE = 0x30C
MAX_DISTANCE = 2_000_000_000  # dec_00182d60.c:42-44
STEP_WINDOW = 2  # whole metres one frame can add at race speeds
FLOAT = struct.Struct("<f")
WORD = struct.Struct("<I")


def read_float(data, offset):
    value = FLOAT.unpack_from(data, offset)[0]
    if not math.isfinite(value):
        raise ValueError(f"non-finite float at offset {offset:#x}")
    return value


def f32(value, chop=False):
    rounded = FLOAT.unpack(FLOAT.pack(value))[0]
    # For round-toward-zero, step back one float if nearest rounded away.
    if chop and abs(rounded) > abs(value):
        bits = WORD.unpack(FLOAT.pack(rounded))[0]
        return FLOAT.unpack(WORD.pack(bits - 1))[0]
    return rounded


def subtract(a, b, ee):
    if not ee:
        return f32(a - b)
    # toolkit_headers/ee.h FADD: retain one guard bit before truncating.
    x = WORD.unpack(FLOAT.pack(a))[0]
    y = WORD.unpack(FLOAT.pack(b))[0]
    gap = ((x >> 23) & 255) - ((y >> 23) & 255)
    if gap > 0:
        y &= 0x80000000 if gap > 24 else 0xffffffff << (gap - 1)
    elif gap < 0:
        x &= 0x80000000 if gap < -24 else 0xffffffff << (-gap - 1)
    return f32(FLOAT.unpack(WORD.pack(x))[0] - FLOAT.unpack(WORD.pack(y))[0], True)


def grip(base, rate, metres, ee):
    loss = f32(f32(rate * f32(metres, ee), ee) / 10000.0)
    return max(f32(1.7), subtract(base, loss, ee))


def engine(cap, metres, ee):
    dist = f32(metres, ee)
    if dist >= 30000.0:
        return cap
    # mul.s precedes div.s [verified: dis_15e910.txt:7-20].
    return f32(f32(cap * dist, ee) / 30000.0)


def wear_tier(elf, torque, stock, ee):
    if stock <= 0:
        raise ValueError("invalid stock torque")
    ratio = f32(f32(torque / stock) * 100.0, ee)
    # Equality stays in the current tier [verified: dec_0015e210.c:100-106].
    for i in range(7):
        threshold = elf[0x3758D8 - ELF_BIAS + i]
        if threshold == 0xff or ratio <= threshold:
            v = elf[0x3758E0 - ELF_BIAS + i]
            return ratio, i, f32(f32(100.0 - v) / 100.0)
    raise ValueError("missing tier sentinel")


def player_car(ram):
    # dec_00161820.c:48 -> dec_0015a050.c:9-14 -> dec_00159ff0.c:9-18.
    head = WORD.unpack_from(ram, 0x375D3C)[0]
    if head + 0x28 > len(ram) or head % 4:
        raise ValueError(f"invalid car list head {head:#x}")
    if not head or not WORD.unpack_from(ram, head + 0x0C)[0]:
        return 0
    car = WORD.unpack_from(ram, head + 0x10 + 0x14)[0]
    if car + 0x7EC > len(ram) or car % 4:
        raise ValueError(f"invalid player pointer {car:#x}")
    return car


def matching_distances(formula, actual):
    """Find the full integer interval, including rounding and clamp plateaus."""
    increasing = formula(0) <= formula(MAX_DISTANCE)

    def boundary(after):
        lo, hi = 0, MAX_DISTANCE + 1
        while lo < hi:
            mid = (lo + hi) // 2
            value = formula(mid)
            before = value < actual if increasing else value > actual
            if before or (after and value == actual):
                lo = mid + 1
            else:
                hi = mid
        return lo

    first = boundary(False)
    if first <= MAX_DISTANCE and formula(first) == actual:
        return [first, boundary(True) - 1]
    return None


def check(actual, expected):
    return dict(actual=actual, expected=expected,
                status="PASS" if actual == expected else "FAIL")


def distance_check(actual, formula, metres):
    result = check(actual, formula(metres))
    if result["status"] == "FAIL":
        result["matching_distance_m"] = matching_distances(formula, actual)
    return result


def inspect_dump(ram, elf, ee):
    if len(ram) != RAM_SIZE:
        raise ValueError(f"expected {RAM_SIZE} bytes of RAM, got {len(ram)}")
    car = player_car(ram)
    if not car:
        return dict(status="SKIP", reason="player list not set up (not in a race)")

    model = struct.unpack_from("<H", ram, 0x375C0C)[0]
    if model >= 176:
        raise ValueError(f"invalid model index {model}")
    spec = 0x2D8EA0 + model * SPEC_SIZE - ELF_BIAS
    stock = read_float(elf, spec + 0x3C)
    copied = ram[car + 0x28:car + 0x28 + SPEC_SIZE]
    diff = sum(a != b for a, b in zip(copied, elf[spec:spec + SPEC_SIZE]))

    def field(offset):
        return read_float(ram, car + offset)

    distance = WORD.unpack_from(ram, car + 0x7E8)[0]
    # Display the u32, but cvt.s.w interprets the word as signed.
    metres = struct.unpack_from("<i", ram, car + 0x7E8)[0]
    torque = field(0x64)
    ratio, tier, expected_cap = wear_tier(elf, torque, stock, ee)
    cap = field(0x3B8)
    max_wear = check(cap, expected_cap)

    flags = WORD.unpack_from(ram, car)[0]
    # dec_0015f160.c:105-117 doubles grip by flags. Also recognize the
    # reported early readings [guess: first 100 m] if flags have changed.
    start = (flags & 0xe4) != 0 or distance < 100
    wheel_fields = [(field(0x394 + 4 * i), field(0x3A4 + 4 * i), field(0x334 + 4 * i))
                    for i in range(4)]
    actual_wear = field(0x3B4)

    def evaluate(d):
        wear = check(actual_wear, engine(cap, d, ee))
        wheels = []
        for base, rate, live in wheel_fields:
            if start and base > 0 and live == f32(2.0 * base):
                result = check(live, f32(2.0 * base))
                result["note"] = "start-of-race 2x"
            else:
                result = check(live, grip(base, rate, d, ee))
            wheels.append(dict(base=base, rate=rate, live_grip=result))
        return wear, wheels

    # The game updates wear (dec_0015f160.c:105-106) before it advances the distance counter
    # (:189), so a dump holds the counter after this frame's step: 0-2 whole metres at race
    # speeds. Every value must agree on one distance in that window [verified: Quick Race dumps,
    # docs/wear.md].
    used = None
    for d in range(metres, max(metres - STEP_WINDOW, 0) - 1, -1):
        wear, wheels = evaluate(d)
        if all(c["status"] == "PASS" for c in [wear] + [w["live_grip"] for w in wheels]):
            used = d
            break
    if used is None:
        wear, wheels = evaluate(metres)
        wear = distance_check(actual_wear, lambda d: engine(cap, d, ee), metres)
        for w, (base, rate, live) in zip(wheels, wheel_fields):
            if w["live_grip"]["status"] == "FAIL":
                w["live_grip"] = distance_check(live, lambda d, b=base, r=rate: grip(b, r, d, ee), metres)

    checks = [max_wear, wear] + [w["live_grip"] for w in wheels]
    passed = all(c["status"] == "PASS" for c in checks)
    return dict(status="PASS" if passed else "FAIL", car=car, model=model,
                distance_m=distance, remainder_m=field(0x7E4), wheels=wheels,
                torque_index=torque, stock_torque=stock, ratio_pct=ratio, tier=tier,
                engine_wear=wear, max_wear=max_wear, spec_diff_bytes=diff, formula_distance_m=used)


def describe(result):
    text = f"{result['actual']:.9g} {result['status']}"
    if "note" in result:
        return text + " (" + result["note"] + ")"
    text += f" (expected {result['expected']:.9g})"
    if "matching_distance_m" in result:
        interval = result["matching_distance_m"]
        if interval is None:
            return text + " no matching whole-metre distance"
        lo, hi = interval
        span = str(lo) if lo == hi else f"{lo}..{hi}"
        text += f" matching distance {span} m"
    return text


def print_report(r):
    print(r["dump"], r["status"], r.get("reason", ""))
    if "reason" in r:
        return
    print(f"  car {r['car']:#010x} model {r['model']}  "
          f"distance {r['distance_m']} m  remainder {r['remainder_m']:.9g} m  "
          f"wear computed at {r['formula_distance_m']} m")
    for i, w in enumerate(r["wheels"]):
        print(f"  wheel {i} base {w['base']:.9g} rate {w['rate']:.9g} "
              f"live grip {describe(w['live_grip'])}")
    print(f"  torque index {r['torque_index']:.9g} stock torque {r['stock_torque']:.9g} "
          f"ratio {r['ratio_pct']:.9g}% tier {r['tier']}")
    print("  engine wear", describe(r["engine_wear"]))
    print("  max wear", describe(r["max_wear"]))
    print(f"  INFO spec copy {r['spec_diff_bytes']} of {SPEC_SIZE} bytes differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path, help="USA SLUS_201.89")
    parser.add_argument("dumps", type=Path, nargs="+", help="32 MiB RAM images")
    parser.add_argument("--json", action="store_true", help="emit an array of dump reports")
    parser.add_argument("--nearest", action="store_true",
                        help="IEEE round-to-nearest instead of the PS2 FPU's rounding (for comparison)")
    args = parser.parse_args()
    try:
        elf = args.elf.read_bytes()
    except OSError as exc:
        parser.error(str(exc))
    if len(elf) < 0x3758E7 - ELF_BIAS or elf[0x3758DE - ELF_BIAS] != 0xff:
        parser.error("truncated ELF or missing SLUS-20189 tier table")

    reports = []
    for path in args.dumps:
        try:
            report = inspect_dump(path.read_bytes(), elf, not args.nearest)
        except (OSError, ValueError, OverflowError, struct.error) as exc:
            report = dict(status="ERROR", reason=str(exc))
        reports.append(dict(dump=str(path), **report))
    if args.json:
        print(json.dumps(reports, indent=2, allow_nan=False))
    else:
        for report in reports:
            print_report(report)
    if any(r["status"] == "FAIL" for r in reports):
        return 1
    return 2 if any(r["status"] == "ERROR" for r in reports) else 0


if __name__ == "__main__":
    raise SystemExit(main())
