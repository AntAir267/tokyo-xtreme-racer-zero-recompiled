"""The car and rival tables, read from the player's own ELF (skipped without one)."""
import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import gamedata

ELF = os.path.expanduser("~/.local/share/txr0-native/disc/SLUS_201.89")


@unittest.skipUnless(os.path.exists(ELF), "no disc files here")
class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(ELF, "rb") as f:
            elf = f.read()
        cls.cars, cls.rivals = gamedata.table(elf, "cars"), gamedata.table(elf, "rivals")

    def test_counts(self):
        self.assertEqual((len(self.cars), len(self.rivals)), (169, 400))

    def test_weight_split_adds_up(self):
        for c in self.cars:
            self.assertAlmostEqual(c["weight_front"] + c["weight_rear"], 1, delta=0.011, msg=c["name"])

    def test_torque_is_the_curve_peak(self):
        same = sum(abs(max(c["torque_curve"]) - c["torque"]) < 0.35 for c in self.cars)
        self.assertGreaterEqual(same, 166)

    def test_plausible(self):
        for c in self.cars:
            self.assertTrue(0.45 < c["wheel_diameter_front"] < 0.9 and 0.45 < c["wheel_diameter_rear"] < 0.9, c["name"])
            self.assertTrue(500 < c["weight"] < 4000 and 1.5 < c["wheelbase"] < 5, c["name"])
            self.assertTrue(all(math.isfinite(x) for x in c["torque_curve"]))

    def test_rivals_drive_real_cars(self):
        self.assertTrue(all(0 <= r["car"] < len(self.cars) for r in self.rivals))


if __name__ == "__main__":
    unittest.main()
