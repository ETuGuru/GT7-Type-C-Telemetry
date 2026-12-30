"""Measure reception cadence and count 0x13E/0x13F/0x150 states in decoded GT7 packets."""

import argparse
import csv
import json
import math
import statistics
import struct
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


def phase(data, active):
    if not active:
        return "inactive"
    speed = struct.unpack_from("<f", data, 0x04C)[0]
    if not math.isfinite(speed):
        raise ValueError("Non-finite speed")
    if speed < 1:
        return "stationary"
    if max(data[0x092], data[0x13D]) > 2:
        return "brake"
    a, b = data[0x091], data[0x13C]
    if a == b == 0:
        return "coast"
    if a == b == 255:
        return "full"
    return "partial" if 0 < b < 255 else "other"


def analyse(records, tick_hz):
    """Consume one file of (monotonic integer tick, decoded bytes) pairs, in arrival order."""
    if tick_hz <= 0:
        raise ValueError("Invalid clock frequency")
    profiles = defaultdict(Counter)
    jitter = Counter()
    lengths = Counter()
    first = previous = None
    clock_start = None
    run = 0
    stats = dict.fromkeys((
        "packets", "duplicates", "backwards", "gap_events", "missing_ids",
        "nonpositive_dt", "over_250ms", "clock_blocks", "exact_30s",
        "game_ms", "block_rx_ticks", "no_car_extended"
    ), 0)
    for tick, data in records:
        if len(data) not in (296, 316, 344, 368) or data[:4] != b"0S7G":
            raise ValueError("Expected a complete decoded packet with GT7 magic")
        pid, lap = struct.unpack_from("<ih", data, 0x070)
        car = struct.unpack_from("<i", data, 0x124)[0]
        flags = struct.unpack_from("<H", data, 0x08E)[0]
        active = car > 0 and (flags & 0x47) == 1
        clock = struct.unpack_from("<i", data, 0x15C)[0] if len(data) == 368 else -1
        lengths[len(data)] += 1
        stats["packets"] += 1
        if previous is None:
            first = tick
        else:
            t, old_id, old_car, old_lap, was_active, old_clock = previous
            dt = tick - t
            jump = pid - old_id
            stats["duplicates"] += jump == 0
            stats["backwards"] += jump < 0
            stats["gap_events"] += jump > 1
            stats["missing_ids"] += max(0, jump - 1)
            stats["nonpositive_dt"] += dt <= 0
            stats["over_250ms"] += dt * 4 > tick_hz
            if jump == 1 and dt > 0:
                jitter[dt * 10000 // tick_hz] += 1  # lower edge in tenths of a ms
            if (jump == 1 and 0 < dt * 4 <= tick_hz and active and was_active
                    and car == old_car and lap == old_lap and old_clock >= 0
                    and clock - old_clock in (16, 17)):
                if run == 0:
                    clock_start = (t, old_clock)
                run += 1
                if run == 1800:
                    game_ms = clock - clock_start[1]
                    stats["clock_blocks"] += 1
                    stats["exact_30s"] += game_ms == 30000
                    stats["game_ms"] += game_ms
                    stats["block_rx_ticks"] += tick - clock_start[0]
                    run = 0
            else:
                run = 0
        previous = tick, pid, car, lap, active, clock

        if len(data) < 344:
            continue
        if car <= 0:
            stats["no_car_extended"] += 1
            continue
        e, f = data[0x13E], data[0x13F]
        values = struct.unpack_from("<5f", data, 0x140)
        if not all(map(math.isfinite, values)):
            raise ValueError("Non-finite value in 0x140–0x153")
        q = any(values[:4])
        aux = values[4]
        group = profiles[car, e, f, phase(data, active)]
        group["packets"] += 1
        group["quartet_nonzero"] += q
        group["positive"] += aux > 0
        group["negative"] += aux < 0
        group["zero"] += aux == 0
        group["both_nonzero"] += q and aux != 0
        no_brake = data[0x092] == data[0x13D] == 0
        group["brake_zero"] += no_brake
        group["brake_zero_positive"] += no_brake and aux > 0
        group["brake_zero_negative"] += no_brake and aux < 0

    if previous is None:
        raise ValueError("Empty recording")
    elapsed = previous[0] - first
    clean = elapsed >= 60 * tick_hz and not any(stats[k] for k in (
        "duplicates", "backwards", "gap_events", "nonpositive_dt", "over_250ms"
    ))
    stats.update(tick_hz=tick_hz, elapsed_ticks=elapsed, eligible=int(clean),
                 rx_hz=(stats["packets"] - 1) * tick_hz / elapsed if elapsed > 0 else None)
    return stats, profiles, lengths, jitter


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if not {"rx_s", "payload_hex"}.issubset(rows.fieldnames or ()):
            raise ValueError("Expected rx_s and payload_hex columns")
        for row in rows:
            try:
                tick = int(Decimal(row["rx_s"]) * 1_000_000_000)
                data = bytes.fromhex(row["payload_hex"])
            except (TypeError, ValueError, ArithmeticError) as error:
                raise ValueError(f"Bad input at line {rows.line_num}") from error
            yield tick, data


def profile_rows(profiles):
    for (car, e, f, label), counts in sorted(profiles.items()):
        yield dict(car_id=car, code_13e=e, code_13f=f, phase=label, **counts)


def rate_summary(rows):
    rates = [float(r["rx_hz"]) for r in rows if int(r["eligible"])]
    return dict(recordings=len(rows), eligible=len(rates),
                median_hz=statistics.median(rates) if rates else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sessions", nargs="+", type=Path, help="One CSV per recording")
    rows = []
    profiles = defaultdict(Counter)
    for number, path in enumerate(parser.parse_args().sessions, 1):
        try:
            stats, groups, sizes, _ = analyse(read_csv(path), 1_000_000_000)
        except (OSError, ValueError) as error:
            parser.error(f"Recording {number}: {error}")
        print(json.dumps(dict(recording=number, sizes=sizes, **stats)))
        rows.append(stats)
        for key, counts in groups.items():
            profiles[key].update(counts)
    print(json.dumps(rate_summary(rows)))
    for row in profile_rows(profiles):
        print(json.dumps(row))


if __name__ == "__main__":
    main()
