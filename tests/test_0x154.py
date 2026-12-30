"""Synthetic tests for the 0x154 timing checks. Run with python -m unittest -v."""

import struct
import tempfile
import unittest
from pathlib import Path

from scripts.check_0x154 import analyse, read_csv


def packet(i, state, signal, *, speed=25, gear=3, lap=1, car=3311, flags=0):
    data = bytearray(368)
    data[:4] = b"0S7G"
    struct.pack_into("<f", data, 0x004, i * 0.4)
    struct.pack_into("<f", data, 0x03C, 5000 - 20 * i)
    struct.pack_into("<f", data, 0x04C, speed)
    struct.pack_into("<iH", data, 0x070, 101 + i, lap)
    struct.pack_into("<H", data, 0x08E, 1 | flags | (state << 3))
    data[0x090] = gear
    struct.pack_into("<f", data, 0x0A4, -80.0 - i)
    struct.pack_into("<f", data, 0x0F8, state)
    struct.pack_into("<i", data, 0x124, car)
    struct.pack_into("<f", data, 0x154, signal)
    data[0x158:0x15C] = b"TTTT"
    return i / 60, bytes(data)


def sample():
    return [packet(i, int(i >= 3), s) for i, s in enumerate((0.2, 0.1, 0.5, 0.5, 1.1))]


class TimingTests(unittest.TestCase):
    def test_return_and_next_packet(self):
        r = analyse(sample())
        for key in ("pair_01", "equal_01", "rpm_change_01", "wheel_change_01",
                    "strict", "repeat", "strict_large", "repeat_large", "pair_11"):
            self.assertEqual(r[key], 1, key)
        self.assertEqual(r["same_next"], 0)

    def test_difference_of_one_float32_step(self):
        data = sample()
        data[3] = packet(3, 1, 0.5 + 2 ** -24)
        r = analyse(data)
        self.assertEqual((r["strict"], r["repeat"], r["equal_01"]), (1, 0, 0))

    def test_zero_and_signed_zero(self):
        data = sample()
        data[2:4] = [packet(2, 0, 0.0), packet(3, 1, -0.0)]
        r = analyse(data)
        self.assertEqual((r["pair_01"], r["equal_01"], r["broad"], r["strict"]),
                         (1, 0, 0, 0))

    def test_low_speed_mismatch(self):
        data = sample()
        data[3] = packet(3, 1, -0.1, speed=14)
        r = analyse(data)
        self.assertEqual((r["broad"], r["mismatch_below_15"], r["pair_01"], r["strict"]),
                         (1, 1, 0, 0))

    def test_discontinuities(self):
        for changed in (packet(4, 1, 0.5), packet(3, 1, 0.5, car=42),
                        packet(3, 1, 0.5, lap=2), packet(3, 1, 0.5, flags=2),
                        (0.50, sample()[3][1]), (0.0, sample()[3][1]), None):
            data = sample()
            data[3] = changed
            r = analyse(data)
            self.assertEqual((r["pair_01"], r["strict"]), (0, 0))

    def test_moving_pair_and_strict_filters_differ(self):
        for options in ({"flags": 1 << 11}, {"gear": 4}):
            data = sample()
            data[3] = packet(3, 1, 0.5, **options)
            r = analyse(data)
            self.assertEqual((r["equal_01"], r["strict"]), (1, 0))
        data = sample()
        frozen = bytearray(data[3][1])
        frozen[4:16] = data[2][1][4:16]
        data[3] = data[3][0], bytes(frozen)
        r = analyse(data)
        self.assertEqual((r["broad_repeat"], r["pair_01"], r["strict"]), (1, 0, 0))

    def test_shift_control(self):
        data = [packet(0, 1, -0.5, gear=2), packet(1, 0, 0.25), packet(2, 0, -0.32083332)]
        r = analyse(data)
        self.assertEqual((r["pair_10"], r["equal_10"], r["shift_100"], r["predictor_pass"]),
                         (1, 0, 1, 1))
        data[2] = packet(2, 0, 0.0)
        self.assertEqual(analyse(data)["predictor_pass"], 0)

    def test_malformed_packets(self):
        time, good = sample()[0]
        bad = bytearray(good)
        struct.pack_into("<f", bad, 0x0F8, 1)
        for payload in (good[:-1], bytes(368), bytes(bad)):
            with self.assertRaises(ValueError):
                analyse([(time, payload)])

    def test_csv_and_explicit_break(self):
        rows = [f"{time},{data.hex()}\n" for time, data in sample()]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "session.csv"
            path.write_text("rx_s,payload_hex\n" + "".join(rows), encoding="utf-8")
            self.assertEqual(analyse(read_csv(path)), analyse(sample()))
            rows.insert(3, ",\n")
            path.write_text("rx_s,payload_hex\n" + "".join(rows), encoding="utf-8")
            self.assertEqual(analyse(read_csv(path))["pair_01"], 0)


if __name__ == "__main__":
    unittest.main()
