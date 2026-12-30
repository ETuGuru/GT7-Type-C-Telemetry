"""Regression checks for the 30 December evidence revision. No private inputs needed."""

import csv
import math
import struct
import unittest
from collections import Counter
from pathlib import Path

from scripts.check_research import check_examples, corner, evidence, inspect_session, motion


def sums(rows, *columns):
    return tuple(sum(int(r[c]) for r in rows) for c in columns)


def packet(i, car=3499, yaw=0.6):
    p = bytearray(368)
    p[:4] = b"0S7G"
    struct.pack_into("<i", p, 0x124, car)
    struct.pack_into("<i", p, 0x070, i)
    struct.pack_into("<f", p, 0x004, i)
    struct.pack_into("<f", p, 0x010, 50)
    struct.pack_into("<f", p, 0x028, 1)
    struct.pack_into("<f", p, 0x030, yaw)
    struct.pack_into("<f", p, 0x04C, 50)
    p[0x08E] = 1
    p[0x091] = p[0x13C] = 255
    p[0x13F] = 1
    p[0x158:0x15C] = b"TTTT"
    return p


class PacketChecks(unittest.TestCase):
    def test_signed_zero(self):
        p = packet(1, 3396)
        p[0x13E] = 4
        p[0x13C] = 50
        struct.pack_into("<II", p, 0x140, 0x80000000, 0x80000000)
        q = p.copy()
        struct.pack_into("<I", q, 0x144, 0)
        r, = inspect_session([(1, p), (2, q)])
        self.assertEqual((r["both_right"], r["split"], r["q_active"],
                          r["q_any_minus_zero"]), (1, 1, 0, 2))

    def test_turn_and_surface_lag(self):
        a, b, c = packet(1), packet(2, yaw=0.552), packet(3, yaw=0)
        a[0x158] = ord("C")
        r, = inspect_session([(1, a), (2, b), (3, c)])
        self.assertEqual((r["predicted_zeros"], r["strict_zeros"]), (1, 1))
        a[0x158] = ord("G")
        r, = inspect_session([(1, a), (2, b), (3, c)])
        self.assertEqual((r["zeros"], r["predicted_zeros"], r["fn"]), (1, 0, 1))
        self.assertNotIn("strict", r)

    def test_motion_and_speed_limits(self):
        p = packet(1)
        self.assertAlmostEqual(motion(p)[1], 0.6)
        for v in (80, 120, 240, 260):
            self.assertEqual(corner(3499, v, 50, 0, 0)[1], 0)
        self.assertAlmostEqual(corner(3334, 180, 50, 0, 0)[1], 0.250169085)
        struct.pack_into("<f", p, 0x028, 0)
        with self.assertRaises(ValueError):
            motion(p)

    def test_no_bridge(self):
        for tick, third in [(3, packet(4)), (2, packet(3)), (300000003, packet(3)),
                            (3, packet(3, 3334)), (3, packet(2))]:
            rows = inspect_session([(1, packet(1)), (2, packet(2)), (tick, third)])
            self.assertFalse(any("eligible" in r for r in rows))

    def test_invalid_input(self):
        bad = packet(1)
        struct.pack_into("<f", bad, 0x154, math.nan)
        for p in (packet(1)[:344], bytes(368), bad):
            with self.assertRaises(ValueError):
                inspect_session([(1, p)])


class PublishedChecks(unittest.TestCase):
    def test_register(self):
        def read(name):
            with (Path(__file__).resolve().parents[1] / "register" / name).open(encoding="utf-8-sig", newline="") as f:
                return list(csv.DictReader(f))
        fields = read("fields.csv")
        self.assertEqual(Counter(r["status"] for r in fields),
                         {"Verified": 97, "Uncertain": 2, "Unassigned": 9})
        covered = [i for r in fields for i in range(int(r["offset"], 16),
                                                   int(r["last_byte"], 16) + 1)]
        self.assertEqual(covered, list(range(368)))
        flags = read("flags.csv")
        self.assertEqual([(int(r["bit"]), int(r["mask_uint16"], 16)) for r in flags],
                         [(b, 1 << b) for b in range(16)])
        self.assertEqual([r["offset"] for r in fields if r["status"] == "Uncertain"],
                         ["0x13E", "0x13F"])

    def test_profiles(self):
        rows = evidence("cars")
        self.assertEqual(len({r["car_id"] for r in rows}), 20)
        complete = [r for r in rows if r["quality"] == "complete"]
        self.assertEqual((len(complete), *sums(complete, "packets", "brake_runs")),
                         (19, 62643, 193))
        self.assertEqual(sums(rows, "packets"), (66240,))
        q, y = set(), set()
        for r in rows:
            self.assertEqual(sum(int(r[c]) for c in ("y_positive", "y_negative",
                                                     "y_plus_zero", "y_minus_zero")),
                             int(r["packets"]))
            if int(r["q_active"]):
                q.add(r["car_id"])
            if int(r["y_positive"]) + int(r["y_negative"]):
                y.add(r["car_id"])
        self.assertEqual((len(q), len(y), len(q | y)), (5, 10, 13))
        self.assertEqual(q & y, {"2108", "3459"})
        setup = evidence("setup-runs")
        self.assertEqual(sums(setup, "runs", "packets", "reread_runs", "reread_packets",
                              "summary_runs", "any_active_packets", "varying_s_runs"),
                         (264, 6379293, 238, 5784983, 26, 0, 264))
        self.assertTrue(all(r["summary_negative_zeros"] == "" for r in setup))

    def test_signs_and_wheel_alignment(self):
        z = evidence("zero-signs")
        self.assertEqual(sums(z, "packets", "both_right", "split", "both_wrong"),
                         (9891, 9864, 26, 1))
        for r in z:
            self.assertEqual(int(r["packets"]), sum(int(r[k]) for k in
                             ("split", "both_wrong", "both_right")))
        wheels = evidence("wheel-ratios")
        self.assertEqual(sums(wheels, "pairs", "match_m1", "match_t", "swapped"),
                         (490, 490, 1, 0))
        for car in {r["car_id"] for r in wheels}:
            by_axle = {r["axle"]: r for r in wheels if r["car_id"] == car}
            f, b = by_axle["front"], by_axle["rear"]
            for key in ["left_peak_abs", "right_peak_abs"]:
                pred = float(b[key]) * float(f["radius_m"]) / float(b["radius_m"])
                self.assertLessEqual(abs(float(f[key]) - pred), 1.28e-7)

    def test_corner_selection(self):
        self.assertEqual(check_examples()["zeros"], 65)
        runs = evidence("corner-runs")
        self.assertEqual(sums(runs, "eligible", "zeros", "predicted_zeros", "fp", "fn",
                              "episodes", "full_zeros", "strict", "strict_zeros",
                              "amplitude_n", "bit10_at_zero", "bit11_at_zero"),
                         (16799, 65, 65, 0, 0, 22, 24, 16791, 64, 10300, 0, 0))
        episodes = evidence("corner-full-episodes")
        self.assertEqual((len(episodes), *sums(episodes, "packets", "predicted_zero_packets")),
                         (11, 24, 24))
        for r in runs:
            self.assertEqual(int(r["eligible"]), sum(int(r[x]) for x in
                             ("positive", "negative", "zeros")))
            self.assertLess(float(r["max_r_nonzero"]), 2)
            if int(r["zeros"]):
                self.assertGreaterEqual(float(r["min_r_zero"]), 2)

    def test_motion_and_crossings(self):
        shift = evidence("shift-response")
        self.assertEqual(sums(shift, "upshifts", "residual_persists", "m4_beats_m3",
                              "m4_beats_v3", "fixed_gear_events"), (947, 922, 905, 903, 269))
        for r in evidence("full-load"):
            for k in ["level", "delta"]:
                change = float(r[f"symmetric_{k}_rmse"]) / float(r[f"separate_{k}_rmse"]) - 1
                self.assertAlmostEqual(100 * change, float(r[k+"_change_pct"]))
        rows = evidence("crossings")
        main = [r for r in rows if r["model"] == "full-load symmetric"]
        for sub in ([r for r in main if r["direction"] == "both"],
                    [r for r in main if r["direction"] != "both"]):
            self.assertEqual(sums(sub, "windows", "observed", "exact", "within_one",
                                  "early", "late", "missed", "spurious"),
                             (2066, 2060, 2016, 2059, 21, 22, 1, 0))

    def test_braking(self):
        rows = evidence("closed-throttle")
        for model, result in [("fixed K and H", 0.001035), ("fixed K", 0.000874),
                              ("shared phases", 0.000873), ("separate phases", 0.000865)]:
            group = [r for r in rows if r["model"] == model]
            self.assertEqual(sums(group, "packets", "upper"), (70768, 855))
            coast = [r for r in group if r["phase"] == "coast"]
            self.assertEqual(sums(coast, "packets", "low_lateral"), (3563, 14))
            brake = [r for r in group if r["phase"] == "braking"]
            self.assertEqual(sums(brake, "packets", "negative", "positive"), (67205, 67107, 98))
            mae = sum(int(r["negative"]) * float(r["negative_mae"]) for r in brake) / 67107
            self.assertEqual(round(mae, 6), result)

    def test_trigger_and_coast(self):
        commands = evidence("trigger")
        self.assertEqual(sums(commands, "samples", "matches"), (507, 506))
        small = [r for r in commands if 1 <= int(r["r2"]) <= 3]
        self.assertEqual(sums(small, "samples", "both_zero", "upper_in_subset"), (81, 81, 43))
        for r in evidence("trigger-detection"):
            self.assertEqual(int(r["upper"]), int(r["tp"]) + int(r["fn"]))
            self.assertEqual(int(r["packets"]), sum(int(r[k]) for k in ("tp", "fp", "fn", "tn")))
        self.assertEqual(sums(evidence("coast"), "files", "with_reference", "raw_packets",
                              "pure", "low_lateral", "both_checks", "eligible_in_runs",
                              "runs_12", "long_30"), (254, 249, 5927375, 22824, 828, 608, 481, 34, 0))


if __name__ == "__main__":
    unittest.main()
