"""Synthetic RAM and ELF fixtures for tools/wearcheck.py."""

import struct
import unittest

from tools import wearcheck


class RoundingTest(unittest.TestCase):
    def test_multiply_before_divide(self):
        cap = wearcheck.f32(0.09)
        # cap * 10000 lies just above the halfway point to the next f32.
        nearest = wearcheck.f32(900.00006103515625 / 30000)
        chopped = wearcheck.f32(900 / 30000)
        self.assertNotEqual(nearest, chopped)
        self.assertEqual(wearcheck.engine(cap, 10000, False), nearest)
        self.assertEqual(wearcheck.engine(cap, 10000, True), chopped)


class WearCheckTest(unittest.TestCase):
    head = 0x420000
    car = 0x500000

    def setUp(self):
        self.elf = bytearray(0x3758E8 - 0xFFF80)
        # Custom boundary and cap to detect baked-in retail tables.
        struct.pack_into("<7B", self.elf, 0x3758D8 - 0xFFF80, 100, 110, 150, 160, 170, 180, 255)
        struct.pack_into("<7B", self.elf, 0x3758E0 - 0xFFF80, 91, 89, 75, 83, 79, 77, 71)
        struct.pack_into("<f", self.elf, 0x2D8EA0 + 2 * 0x30C + 0x3C - 0xFFF80, 16.0)

        self.ram = bytearray(32 * 1024 * 1024)
        struct.pack_into("<H", self.ram, 0x375C0C, 2)
        struct.pack_into("<I", self.ram, 0x375D3C, self.head)
        struct.pack_into("<I", self.ram, self.head + 4, 0xffffffff)  # unused next
        struct.pack_into("<I", self.ram, self.head + 12, 1)
        struct.pack_into("<I", self.ram, self.head + 0x24, self.car)
        self.put(0x64, "f", 24.0)
        self.put(0x7E4, "fI", 0.75, 15000)
        self.put(0x394, "4f", 3, 3, 3, 3)
        self.put(0x3A4, "4f", 0.25, 0.5, 0.75, 1)
        self.put(0x334, "4f", 2.625, 2.25, 1.875, 1.7)
        self.put(0x3B4, "2f", 0.125, 0.25)

    def put(self, offset, fmt, *values):
        struct.pack_into("<" + fmt, self.ram, self.car + offset, *values)

    def report(self):
        return wearcheck.inspect_dump(self.ram, self.elf, False)

    def test_slot_zero_tier_equality_and_floor(self):
        r = self.report()
        self.assertEqual(r["status"], "PASS")
        self.assertEqual((r["model"], r["car"], r["tier"]), (2, self.car, 2))
        self.assertEqual(r["spec_diff_bytes"], 1)  # 16.0 -> 24.0
        self.put(0x28 + 0x30B, "B", 1)
        self.assertEqual(self.report()["spec_diff_bytes"], 2)

    def test_empty_list(self):
        struct.pack_into("<I", self.ram, self.head + 12, 0)
        self.assertEqual(self.report()["status"], "SKIP")

    def test_start(self):
        self.put(0x7E8, "I", 0)
        self.put(0x3B4, "f", 0)
        self.put(0x334, "4f", 6, 6, 6, 6)
        r = self.report()
        self.assertEqual(r["status"], "PASS")
        self.assertEqual(r["wheels"][0]["live_grip"]["note"], "start-of-race 2x")

    def test_distance_advanced(self):
        # Up to two metres past the formula's distance: the counter's step after the wear update.
        self.put(0x7E8, "I", 15002)
        r = self.report()
        self.assertEqual(r["status"], "PASS")
        self.assertEqual(r["formula_distance_m"], 15000)
        self.put(0x7E8, "I", 15003)
        r = self.report()
        self.assertEqual(r["status"], "FAIL")
        for c in (r["engine_wear"], r["wheels"][0]["live_grip"]):
            self.assertEqual(c["matching_distance_m"], [15000, 15000])

    def test_saturation_and_sentinel(self):
        self.put(0x64, "f", 48)
        self.put(0x7E8, "I", 60000)
        self.put(0x334, "4f", 1.7, 1.7, 1.7, 1.7)
        self.put(0x3B4, "2f", 0.29, 0.29)
        self.assertEqual(self.report()["status"], "PASS")
        self.put(0x3B8, "f", 0.25)
        self.assertEqual(self.report()["max_wear"]["status"], "FAIL")
        self.assertIsNone(self.report()["engine_wear"]["matching_distance_m"])
