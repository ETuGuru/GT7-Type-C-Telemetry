"""Recheck turn examples or inspect private decoded Type C CSV recordings locally."""

import argparse
import csv
import json
import math
import struct
from collections import Counter, defaultdict, deque
from pathlib import Path

if __package__:
    from .check_udp_profiles import read_csv
else:
    from check_udp_profiles import read_csv

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
# Longitudinal onset in km/h, maximum raw 0x150, heading scale in m/s².
PARAMETERS = {
    3499: (120, 0.400270536, 13.87637101218419),
    3334: (80, 0.250169085, 14.77714111805549),
}


def evidence(name):
    with (EVIDENCE / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def corner(car, speed_kmh, speed_mps, heading_rate, c_count):
    """Previous longitudinal speed, previous 3D speed and body yaw, surfaces two IDs back."""
    if car not in PARAMETERS or c_count not in range(5):
        raise ValueError("Unsupported car or C surface count")
    if speed_mps < 0 or not all(map(math.isfinite, (speed_kmh, speed_mps, heading_rate))):
        raise ValueError("Invalid motion")
    onset, peak, scale = PARAMETERS[car]
    envelope = peak * max(0, min((speed_kmh - onset) / (160 - onset),
                                 1, (240 - speed_kmh) / 40))
    ratio = speed_mps * abs(heading_rate) / (scale * (1 - 0.0125 * c_count))
    return ratio, envelope * max(0, min(1, 2 - ratio))


def motion(packet):
    """Project world up through the inverse XYZW rotation. The vertical axis is Y."""
    vx, vy, vz, x, y, z, w, wx, wy = struct.unpack_from("<9f", packet, 0x010)
    if not math.isclose(x*x + y*y + z*z + w*w, 1, abs_tol=0.001):
        raise ValueError("Invalid orientation quaternion")
    nx = 2 * (x*y + z*w)
    ny = 1 - 2 * (x*x + z*z)
    den = nx*nx + ny*ny
    if den < 1e-12:
        raise ValueError("Undefined heading")
    return math.hypot(vx, vy, vz), (nx*wx + ny*wy) / den


def check_examples():
    """Recompute all supplied examples. These rows deliberately oversample zeros."""
    params = {r["run"]: r for r in evidence("corner-runs")}
    counts = Counter()
    for i, row in enumerate(evidence("corner-examples"), 2):
        run = row["run"]
        car = {"GR010": 3499, "R18": 3334}[run.split("-")[0]]
        summary = params[run]
        actual = tuple(float(summary[k]) for k in ("onset_kmh", "peak", "h_mps2"))
        if any(not math.isclose(x, y, rel_tol=1e-13)
               for x, y in zip(actual, PARAMETERS[car])):
            raise ValueError(f"Incorrect parameters for {run}")
        ratio, predicted = corner(car, float(row["prev_long_kmh"]),
                                  float(row["prev_speed_mps"]),
                                  float(row["prev_heading_rad_s"]), int(row["c_two_back"]))
        y = float(row["y"])
        if not math.isfinite(y) or not math.isclose(ratio, float(row["r"]), abs_tol=1e-12):
            raise ValueError(f"Ratio or signal mismatch at CSV line {i}")
        zero = y == 0
        if int(row["zero"]) != zero or (ratio >= 2) != zero:
            raise ValueError(f"Zero mismatch at CSV line {i}")
        if zero and math.copysign(1, y) < 0:
            raise ValueError(f"Unexpected negative zero at CSV line {i}")
        full = int(row["full"])
        if full and abs(predicted - y) > 2e-5:
            raise ValueError(f"Full-throttle amplitude mismatch at CSV line {i}")
        counts.update(examples=1, zeros=int(zero), full_zeros=full * zero)
    if counts != dict(examples=77, zeros=65, full_zeros=24):
        raise ValueError(f"Unexpected sample totals {counts}")
    return dict(counts)


def clean(data):
    flags = struct.unpack_from("<H", data, 0x08E)[0]
    return flags & 0x47 == 1 and all(code in b"TC" for code in data[0x158:0x15C])


def full(data):
    return data[0x091] == data[0x13C] == 255 and data[0x092] == data[0x13D] == 0


def inspect_session(records):
    """Keep actual history. Report the two-clean-packet and strict motion screens."""
    stats = defaultdict(Counter)
    history = deque(maxlen=2)
    last = None
    for tick, data in records:
        if len(data) != 368 or data[:4] != b"0S7G":
            raise ValueError("Expected decoded 368-byte Type C packet")
        car = struct.unpack_from("<i", data, 0x124)[0]
        packet_id = struct.unpack_from("<i", data, 0x070)[0]
        key = (car, data[0x13E], data[0x13F])
        if car <= 0:
            history.clear()
            last = None
            continue
        row = stats[key]
        q1, q2, q3, q4, y, s = struct.unpack_from("<6f", data, 0x140)
        if not all(map(math.isfinite, (q1, q2, q3, q4, y, s))):
            raise ValueError("Non-finite signal")
        words = struct.unpack_from("<5I", data, 0x140)
        row.update(packets=1, q_active=int(any((q1, q2, q3, q4))),
                   q_any_minus_zero=int(0x80000000 in words[:4]),
                   y_minus_zero=int(words[4] == 0x80000000),
                   y_active=int(y != 0), s_negative=int(s < 0), s_above_one=int(s > 1))
        if key[1] == 4:
            expected = 0x80000000 if data[0x13C] < 51 or data[0x13D] > 0 else 0
            row.update(both_right=int(words[:2] == (expected, expected)),
                       split=int(q1 == q2 == 0 and words[0] != words[1]),
                       unexpected_q=int(any((q1, q2, q3, q4))))
        if (last is None or key != last[0] or packet_id != last[1] + 1
                or not 0 < tick - last[2] <= 250_000_000):
            history.clear()
        last = (key, packet_id, tick)
        if (car in PARAMETERS and len(history) == 2 and clean(data)
                and clean(history[-1]) and data[0x13C] >= 51
                and data[0x092] == data[0x13D] == 0):
            before, prev = history
            v = 3.6 * struct.unpack_from("<f", prev, 0x04C)[0]
            if not math.isfinite(v):
                raise ValueError("Non-finite longitudinal speed")
            if PARAMETERS[car][0] < v < 240:
                ratio, expected_y = corner(car, v, *motion(prev),
                                           before[0x158:0x15C].count(b"C"))
                row.update(eligible=1, zeros=int(y == 0), predicted_zeros=int(ratio >= 2),
                           fp=int(ratio >= 2 and y != 0), fn=int(ratio < 2 and y == 0))
                if (clean(before) and before[0x074:0x076] == prev[0x074:0x076] == data[0x074:0x076]
                        and before[4:16] != prev[4:16] and prev[4:16] != data[4:16]):
                    row.update(strict=1, strict_zeros=int(y == 0))
                if full(prev) and full(data):
                    row.update(full=1, full_zeros=int(y == 0))
                    if v > 100 and clean(before):
                        row.update(amplitude_n=1, errors_above_2e_5=int(abs(y-expected_y) > 2e-5))
        history.append(data)
    return [dict(car_id=k[0], code_13e=k[1], code_13f=k[2], **v)
            for k, v in sorted(stats.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sessions", nargs="*", type=Path, help="CSV with rx_s and payload_hex")
    paths = parser.parse_args().sessions
    try:
        if not paths:
            print(json.dumps(check_examples()))
        for i, path in enumerate(paths, 1):
            print(json.dumps(dict(recording=i, profiles=inspect_session(read_csv(path)))))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
