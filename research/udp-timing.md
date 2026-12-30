# GT7 UDP reception and lap timing

[Research index](README.md) · [Experiment glossary](../docs/glossary.md) · [Data](../evidence/README.md) · [Run the checks](../scripts/README.md)

**29 December 2026** · [Field register](../register/fields.csv) · [Per-recording measurements](../evidence/udp-rates.csv) · [Replication script](../scripts/check_udp_profiles.py)

**59.942141 Hz** is the median UDP reception rate across the 108 automated recordings of tests 161–264, including repeat attempts. The median for all 302 eligible recordings is **59.942122 Hz**. All 302 rates are closer to 60000/1001 Hz (about 59.940060 Hz) than to 60 Hz.

The receiver reads a monotonic PC clock immediately after the UDP receive call returns. With continuous packet IDs, this estimates the average rate of the stream reaching the receiver. The archive has no console send timestamps or independent clock calibration. Six decimal places allow the calculation to be checked. They do not establish that level of physical accuracy.

## Which recordings contribute?

| Recording group | Files | Eligible | Median Hz |
| --- | ---: | ---: | ---: |
| Training tests 1–160 | 160 | 160 | 59.942097 |
| Automated tests 161–264 | 108 | 108 | **59.942141** |
| Other tests and controls | 85 | 27 | 59.942065 |
| Follow-up recordings | 7 | 7 | 59.942150 |
| **Complete archive** | **360** | **302** | **59.942122** |

The earlier 353-file analysis included the first three groups. Its median was 59.942121 Hz over 295 eligible files. The seven follow-ups account for the difference between archive totals. The 108 automated files contain 3,075,873 packets from 104 numbered tests. A repeat recording counts as a file, not as a new independent test.

The archive contains 7,190,524 packets, including 7,184,461 Type C packets in 352 recordings. All 302 eligible files were Type C. The median gives each file equal weight. The 5th–95th percentiles across those files are 59.941380–59.942321 Hz. Pooling intervals and elapsed time gives 59.941867 Hz.

### Calculation and exclusions

For each recording use the number of intervals between the first and last packets and the stored monotonic tick frequency, 10 MHz in this archive.

```text
elapsed_ticks = last_tick − first_tick
rx_hz = (packets − 1) × tick_hz / elapsed_ticks
```

Require at least 60 seconds elapsed, each packet ID at `0x070` increasing by one, and each receive interval greater than zero and at most 250 ms. Include all phases of an eligible recording. Do not select files by their proximity to either proposed rate.

- 56 files were shorter than 60 seconds. Two further files failed the continuity criteria.
- Across all 360 files there were no adjacent duplicate IDs, backwards steps or nonpositive time intervals. Four forward gaps in one file account for 4,072 skipped IDs. The data cannot locate the loss at the console, network or host.
- Five receive intervals exceeded 250 ms. One occurred with consecutive IDs. Across 7,190,160 positive intervals with consecutive IDs, the median fell in the 16.6–16.7 ms bin. The 5th and 95th percentiles fell in 15.8–15.9 and 17.5–17.6 ms bins. Each bin includes its lower bound. Arrival jitter also includes host scheduling and buffering.

## What the lap timer measures

A separate check examines continuous stretches of **all** Type C recordings. It can use part of a file excluded from the whole-file rate calculation. This explains why the two selections differ.

| Quantity | Observed |
| --- | ---: |
| Files with eligible lap-timer blocks | 295 |
| Blocks of 1,800 successive intervals | 3,023 |
| Blocks advancing exactly 30,000 game ms | 3,023 |
| Total on the lap timer | 90,690.000 s |
| Total elapsed on the receiver | 90,777.457 s |
| Extra receiver time per hour of lap time | **3.472 s** |

The timer at `0x15C` must be nonnegative and advance by 16 or 17 ms on each interval. Require the same positive car ID and same lap value, consecutive packet IDs, receive gaps in (0, 250 ms], bit 0 set and bits 1, 2 and 6 clear at `0x08E`. Reset on any failure. Count disjoint sets of 1,800 intervals. Adjacent blocks may share one endpoint. The 16/17 ms filter does not force the sum to 30,000 ms.

The result supports **60 packet intervals per second of lap time** in these blocks. [Chi-Ho’s proposed 60000/1001 Hz rate](https://github.com/Nenkai/PDTools/issues/14#issuecomment-8118253119) would imply 3.6 extra seconds per game hour. Our host measurements support the scale of that difference. The exact rational rate and the number of internal physics steps per packet remain unresolved.

Use receiver timestamps to study delivery, gaps and jitter. Use the validated lap clock for quantities expressed in game time. Applying 60 Hz to a first derivative intended in receiver time would increase its scale by about 0.097% at the measured median rate. Model timing is unchanged.

## Reproduce the result

Run the following from the repository root with Python 3.9 or later. The first command checks the published tables and synthetic cases, including a timer sequence that advances by 17 ms throughout. The second runs on one or more of your own recordings.

```sh
python -m unittest -v tests.test_udp_profiles
python scripts/check_udp_profiles.py session-a.csv session-b.csv
```

Use one UTF-8 CSV per recording with header `rx_s,payload_hex`. Preserve every received row in arrival order, including duplicates and gaps. Provide decimal monotonic receive time in seconds and the full decoded packet in hexadecimal. The script accepts 296, 316, 344 and 368 bytes and reports each recording, the median over eligible files and [signal counts](powertrain-signals.md). It converts seconds to integer nanoseconds. Compare durations after dividing ticks by the corresponding frequency.

The published [CSV](../evidence/udp-rates.csv) contains one row per recording without paths, network identifiers, absolute timestamps or payloads. `period` groups UTC start dates into 27 November–5 December and 10–28 December 2026. A zero block count means no eligible block. To reproduce the median, recompute `rx_hz` from the tick columns, apply the exclusions above and use the median of those rates. For the lap comparison sum `block_rx_ticks / tick_hz` and `game_ms / 1000` separately. The tables allow independent arithmetic checks. Repeating the packet analysis requires local captures.
