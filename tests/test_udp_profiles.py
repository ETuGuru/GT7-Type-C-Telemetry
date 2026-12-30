"""Synthetic edge cases and cross-checks of the published aggregate tables."""

import csv
import struct
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from scripts.check_udp_profiles import analyse, rate_summary


def packet(pid, *, size=368, clock=0, car=3311, flags=1, lap=1, codes=(0, 0),
           throttle=255, brake=0, signal=0.0, wheel=0.0):
    data = bytearray(size)
    data[:4] = b"0S7G"
    struct.pack_into("<f", data, 0x04C, 30)
    struct.pack_into("<ih", data, 0x070, pid, lap)
    struct.pack_into("<H", data, 0x08E, flags)
    data[0x091:0x093] = bytes([throttle, brake])
    struct.pack_into("<i", data, 0x124, car)
    if size >= 344:
        data[0x13C:0x140] = bytes([throttle, brake, *codes])
        struct.pack_into("<f", data, 0x14C, wheel)
        struct.pack_into("<f", data, 0x150, signal)
    if size == 368:
        struct.pack_into("<i", data, 0x15C, clock)
    return bytes(data)


class PacketChecks(unittest.TestCase):
    def test_intervals_and_clock(self):
        rows = ((i * 1001, packet(i, clock=i * 1000 // 60)) for i in range(3601))
        s, _, _, _ = analyse(rows, 60000)
        self.assertAlmostEqual(s["rx_hz"], 60000 / 1001)
        self.assertEqual((s["eligible"], s["exact_30s"], s["game_ms"]), (1, 2, 60000))
        self.assertEqual(s["block_rx_ticks"], 3600 * 1001)

    def test_integrity(self):
        rows = [(0, packet(0)), (250, packet(1)), (251, packet(1)),
                (252, packet(4)), (252, packet(3)), (60001, packet(4))]
        s = analyse(rows, 1000)[0]
        self.assertEqual(s["eligible"], 0)
        self.assertEqual([s[k] for k in ("duplicates", "gap_events", "missing_ids",
                                         "nonpositive_dt", "backwards", "over_250ms")],
                         [1, 1, 2, 1, 1, 1])

    def test_clock_is_not_forced_to_30_seconds(self):
        rows = ((i * 17, packet(i, clock=i * 17)) for i in range(1801))
        s = analyse(rows, 1000)[0]
        self.assertEqual((s["clock_blocks"], s["exact_30s"], s["game_ms"]), (1, 0, 30600))

    def test_lap_or_pause_breaks_a_clock_run(self):
        for change in ({"lap": 2}, {"flags": 3}, {"car": 3334}):
            rows = ((i, packet(i, clock=i * 1000 // 60, **(change if i == 800 else {})))
                    for i in range(1801))
            self.assertEqual(analyse(rows, 60)[0]["clock_blocks"], 0)

    def test_unavailable_fields_and_no_car(self):
        rows = [(0, packet(0, size=296)), (1, packet(1, size=316)),
                (2, packet(2, car=0)), (3, packet(3, size=344, signal=-0.0))]
        s, g, sizes, _ = analyse(rows, 60)
        self.assertEqual((s["no_car_extended"], len(sizes), len(g)), (1, 4, 1))
        self.assertEqual(g[3311, 0, 0, "full"]["zero"], 1)

    def test_signal_activity_is_measured_independently_of_codes(self):
        rows = [(0, packet(0, codes=(2, 1), signal=-0.2, wheel=1.5, brake=2)),
                (1, packet(1, codes=(2, 1), signal=1.1, brake=3)),
                (2, packet(2, codes=(2, 1), signal=-0.1, throttle=0))]
        g = analyse(rows, 60)[1]
        full = g[3311, 2, 1, "full"]
        self.assertEqual((full["both_nonzero"], full["negative"], full["brake_zero"]), (1, 1, 0))
        self.assertEqual(g[3311, 2, 1, "brake"]["positive"], 1)
        self.assertEqual(g[3311, 2, 1, "coast"]["negative"], 1)

    def test_reject_invalid_data(self):
        for payload in (b"", bytes(368), packet(0, signal=float("nan"))):
            with self.assertRaises(ValueError):
                analyse([(0, payload)], 60)


def table(name):
    with (Path(__file__).resolve().parents[1] / "evidence" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class ArchiveChecks(unittest.TestCase):
    def test_recalculate_rates_from_ticks(self):
        rows = table("udp-rates.csv")
        for r in rows:
            tick_hz = int(r["tick_hz"])
            elapsed = int(r["elapsed_ticks"])
            r["rx_hz"] = (int(r["packets"]) - 1) * tick_hz / elapsed
            expected = elapsed >= 60 * tick_hz and not any(int(r[k]) for k in (
                "duplicates", "gap_events", "backwards", "nonpositive_dt", "over_250ms"
            ))
            self.assertEqual(int(r["eligible"]), expected)
        for group, n, eligible, median in [
            ("automated_161_264", 108, 108, 59.942141), ("training_1_160", 160, 160, 59.942097),
            ("first_353", 353, 295, 59.942121), ("all", 360, 302, 59.942122)
        ]:
            subset = [r for r in rows if group == "all" or r["cohort"] == group
                      or (group == "first_353" and r["cohort"] != "follow_up")]
            summary = rate_summary(subset)
            self.assertEqual((len(subset), summary["eligible"]), (n, eligible))
            self.assertEqual(round(summary["median_hz"], 6), median)
        self.assertEqual(sum(int(r["packets"]) for r in rows), 7190524)
        self.assertEqual(sum(int(r["clock_blocks"]) for r in rows), 3023)
        self.assertEqual(sum(int(r["exact_30s"]) for r in rows), 3023)
        self.assertEqual(sum(int(r["game_ms"]) for r in rows), 90690000)
        rx_time = sum(int(r["block_rx_ticks"]) / int(r["tick_hz"]) for r in rows)
        self.assertAlmostEqual(rx_time, 90777.4567791, places=6)
        self.assertEqual(sum(int(r["missing_ids"]) for r in rows), 4072)
        self.assertEqual(sum(int(r["over_250ms"]) for r in rows), 5)

    def test_profile_counts_and_periods(self):
        rows = table("powertrain-counts.csv")
        codes = defaultdict(set)
        totals = Counter()
        for row in rows:
            car = row["car_id"]
            pair = int(row["code_13e"]), int(row["code_13f"])
            codes[car].add(pair)
            n = int(row["packets"])
            self.assertEqual(sum(int(row[k]) for k in ("positive", "negative", "zero")), n)
            self.assertEqual(int(row["both_nonzero"]), 0)
            if pair[0] == 0:
                self.assertEqual(int(row["quartet_nonzero"]), 0)
            if pair[1] == 0:
                self.assertEqual(int(row["zero"]), n)
            if row["period"] == "later":
                self.assertEqual(pair, (0, 0))
            totals[pair] += n
        self.assertEqual(len(codes), 23)
        self.assertTrue(all(len(pairs) == 1 for pairs in codes.values()))
        self.assertEqual(totals, {(0, 0): 6915552, (0, 1): 81621, (9, 0): 188370})
        eligible = sum(int(r["packets"]) - int(r["no_car_extended"])
                       for r in table("udp-rates.csv") if int(r["size_bytes"]) >= 344)
        self.assertEqual(sum(totals.values()), eligible)

    def test_polarity_and_brake_threshold(self):
        selected = [r for r in table("powertrain-counts.csv") if r["code_13f"] == "1"]

        def counts(phase):
            return tuple(sum(int(r[k]) for r in selected if r["phase"] == phase)
                         for k in ("positive", "negative", "zero", "brake_zero_negative"))

        self.assertEqual(counts("full"), (25692, 1, 3986, 0))
        full = [r for r in selected if r["phase"] == "full"]
        self.assertEqual(sum(int(r["brake_zero"]) for r in full), 29669)
        self.assertEqual(sum(int(r["brake_zero_positive"]) for r in full), 25692)
        self.assertTrue(all(r["brake_zero_positive"] == r["positive"] for r in selected))
        self.assertEqual(sum(int(r["positive"]) for r in selected), 39833)
        self.assertEqual(sum(int(r["negative"]) for r in selected), 16373)
        self.assertEqual(sum(int(r["zero"]) for r in selected), 25415)
        self.assertEqual(counts("brake")[:3], (0, 11301, 1934))
        self.assertEqual(counts("coast")[:3], (0, 3299, 810))
        self.assertEqual(counts("partial")[:3], (13044, 1551, 5179))


if __name__ == "__main__":
    unittest.main()
