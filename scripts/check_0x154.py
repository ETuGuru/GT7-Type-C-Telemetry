"""Check 0x154 timing in one or more local, already decoded GT7 Type C sessions."""

import argparse
import csv
import json
import math
import struct
from collections import Counter, deque
from pathlib import Path
from typing import NamedTuple


class Frame(NamedTuple):
    time: float
    packet: int
    car: int
    lap: int
    flags: int
    gear: int
    speed: float
    road: bool
    position: tuple
    height: float
    wheels: bytes
    rpm: float
    signal: float
    word: bytes


def decode(time, data):
    if len(data) != 368 or data[:4] != b"0S7G":
        raise ValueError("Expected one decoded 368-byte Type C packet with GT7 magic")
    flags = struct.unpack_from("<H", data, 0x08E)[0]
    if struct.unpack_from("<f", data, 0x0F8)[0] != ((flags >> 3) & 1):
        raise ValueError("0x0F8 differs from flag bit 3. Check this capture separately.")
    x, y, z = struct.unpack_from("<fff", data, 0x004)
    rpm = struct.unpack_from("<f", data, 0x03C)[0]
    speed = struct.unpack_from("<f", data, 0x04C)[0]
    signal = struct.unpack_from("<f", data, 0x154)[0]
    if not all(map(math.isfinite, (time, x, y, z, rpm, speed, signal))):
        raise ValueError("Non-finite timestamp or channel")
    packet, lap = struct.unpack_from("<iH", data, 0x070)
    car = struct.unpack_from("<i", data, 0x124)[0]
    return Frame(time, packet, car, lap, flags, data[0x090] & 15, speed,
                 data[0x158:0x15C] == b"TTTT", (x, z), y, data[0x0A4:0x0B4],
                 rpm, signal, data[0x154:0x158])


def check_pair(p, f, counts):
    """Two linked packets. The lap ID must match but can be a sentinel value."""
    if min(p.speed, f.speed) < 15 or (p.position == f.position and p.height == f.height):
        return
    before, after = p.flags & 8, f.flags & 8
    if not before and after:
        counts["pair_01"] += 1
        counts["equal_01"] += p.word == f.word
        counts["rpm_change_01"] += p.rpm != f.rpm
        counts["wheel_change_01"] += p.wheels != f.wheels
        counts["above_002_01"] += abs(p.signal) > 0.02
    elif before and not after:
        counts["pair_10"] += 1
        counts["equal_10"] += p.word == f.word
    elif before and after:
        counts["pair_11"] += 1
        counts["equal_11"] += p.word == f.word


def check_shift(a, b, c, counts):
    """Test the historical two-sample predictor on a one-gear shift into state 0."""
    scale = max(abs(a.signal), abs(b.signal))
    if (min(a.speed, b.speed, c.speed) < 15 or scale < 0.01
            or not a.gear or b.gear != c.gear or not 1 <= c.gear <= 8
            or abs(a.gear - b.gear) != 1):
        return
    predicted = 0.05333317193165447 * b.signal + 0.6683332329757738 * a.signal
    counts["shift_100"] += 1
    counts["predictor_pass"] += abs(c.signal - predicted) <= 1e-6 * scale


def check_return(window, counts):
    """Compare the last 0 and the first 1, then check the next packet separately."""
    _, _, p, r, following = window
    if p.signal == 0 or p.rpm == r.rpm or not 1 <= r.gear <= 8:
        return
    if any(f.gear != r.gear or f.speed < 15 or not f.road or f.flags & 0x800
           for f in window):
        return
    if any(f.position == g.position for f, g in zip(window, window[1:])):
        return
    equal = p.word == r.word
    counts["strict"] += 1
    counts["repeat"] += equal
    counts["same_next"] += r.word == following.word
    if abs(p.signal) > 0.05:
        counts["strict_large"] += 1
        counts["repeat_large"] += equal


def analyse(records):
    """Consume (monotonic seconds, decoded payload) pairs. None breaks continuity."""
    counts = Counter(dict.fromkeys((
        "packets", "pair_01", "equal_01", "rpm_change_01", "wheel_change_01",
        "above_002_01", "pair_10", "equal_10", "pair_11", "equal_11",
        "broad", "broad_repeat", "mismatch_below_15", "strict", "repeat",
        "same_next", "strict_large", "repeat_large", "shift_100", "predictor_pass"
    ), 0))
    recent = deque(maxlen=5)
    states = 0
    for record in records:
        if record is None:
            recent.clear()
            continue
        f = decode(*record)
        counts["packets"] += 1
        if (f.flags & 0x47) != 1 or f.car <= 0:
            recent.clear()
            continue
        if recent:
            p = recent[-1]
            if (f.packet != p.packet + 1 or f.car != p.car or f.lap != p.lap
                    or not 0 < f.time - p.time <= 0.250):
                recent.clear()
            else:
                check_pair(p, f, counts)
        if not recent:
            states = 0
        recent.append(f)
        states = ((states << 1) | ((f.flags >> 3) & 1)) & 0b11111
        if not 1 <= f.lap < 32768:
            continue
        if len(recent) >= 3:
            if states & 7 == 0b100:
                check_shift(recent[-3], recent[-2], f, counts)
            elif states & 7 == 0b001 and recent[-2].signal != 0:
                equal = recent[-2].word == f.word
                counts["broad"] += 1
                counts["broad_repeat"] += equal
                counts["mismatch_below_15"] += not equal and f.speed < 15
        if len(recent) == 5 and states == 0b00011:
            check_return(tuple(recent), counts)
    return dict(counts)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if not {"rx_s", "payload_hex"}.issubset(rows.fieldnames or ()):
            raise ValueError("CSV needs rx_s and payload_hex columns")
        for row in rows:
            if row["rx_s"] == "" and row["payload_hex"] == "":
                yield None
                continue
            try:
                yield float(row["rx_s"]), bytes.fromhex(row["payload_hex"])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Bad input at line {rows.line_num}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sessions", nargs="+", type=Path, help="One CSV per session")
    for number, path in enumerate(parser.parse_args().sessions, 1):
        try:
            print(json.dumps({"session": number, **analyse(read_csv(path))}))
        except (OSError, ValueError) as error:
            parser.error(f"Session {number}: {error}")


if __name__ == "__main__":
    main()
