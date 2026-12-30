# GT7 powertrain signals at 0x13E, 0x13F and 0x150

[Research index](README.md) · [Experiment glossary](../docs/glossary.md) · [Data](../evidence/README.md) · [Run the checks](../scripts/README.md)

**29 December 2026** · [Counts by car and driving phase](../evidence/powertrain-counts.csv) · [Replication script](../scripts/check_udp_profiles.py) · [Field register v3.28](../register/fields.csv)

> **Scope update, 30 December 2026.** This page preserves the original 23-ID sample. The [subsequent 20-car study](powertrain-20.md) adds direct observations of code 4, the Chaparral 2X and simultaneous channel activity. The [cornering analysis](cornering.md) covers the GR010 and R18 positive branch. Counts below refer only to the earlier archive.

**Observed across 23 car IDs.** Each car ID kept one pair of codes at `0x13E` and `0x13F`. A value of 1 at `0x13F` persisted during positive, negative and zero readings of `0x150`. It cannot serve as an on/off indicator of current activity. The exact meanings of both bytes remain unresolved.

## What the archive establishes

The analysis uses 7,185,543 packets with a positive car ID and sufficient payload length. This includes 7,183,743 Type C packets and 1,800 packets of 344 bytes. We excluded 718 Type C packets with no positive car ID and 4,263 shorter packets lacking the fields. Missing fields never enter the zero counts.

| `0x13E` | `0x13F` | Car IDs | Packets | Any wheel channel nonzero | `0x150` nonzero | `0x150` zero |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 18 | 6,915,552 | 0 | 0 | 6,915,552 |
| 0 | 1 | 4 | 81,621 | 0 | 56,206 | 25,415 |
| 9 | 0 | 1 | 188,370 | 173,444 | 0 | 188,370 |

- **`0x13E`** correlates with the four channels at `0x140`, `0x144`, `0x148` and `0x14C`. Only the Škoda Vision GT carried 9 locally. The code remained 9 in 14,926 packets with all four channels at zero. One model cannot identify what the code or its individual bits mean.
- **`0x13F`** distinguishes two profiles found on electric cars. It was 0 on the Škoda and 1 on the Opel and Xiaomi. The Audi and Toyota hybrids also carried 1. This rules out a universal electric-car indicator. [Chi-Ho’s alternative-propulsion hypothesis](https://github.com/Nenkai/PDTools/issues/14#issuecomment-8129464527) remains open. The earlier 23-ID archive contained no Chaparral 2X.
- **`0x150`** varies with operating conditions on the four models below. Its sign is associated with driving and recovery on these cars. The physical units, scale, delay and exact internal quantity remain open. Zero cannot rule out energy recovery on a different architecture.

### The version boundary matters

All local recordings with a nonzero code were captured between 27 November and 5 December 2026. **None of those five models appears in the 10–28 December group.** The later group contributes 6,693,850 eligible packets from 14 car IDs, all with codes (0, 0). These observations cannot establish whether the [1.73 update](https://www.gran-turismo.com/gb/gt7/news/00_4188406.html) changed either code or the active behaviour of `0x150`. The [timing difference found at 0x154](0x154.md) cannot be transferred to these fields.

The complete local sample has no simultaneous nonzero wheel group and `0x150`. Treat this as a sample property. Earlier external references in the register include a Corvette CX.R with codes (2, 1) and a Tomahawk X with a pneumatic auxiliary system. Those references are separate from the local counts. They caution against interpreting `0x13E` as a motor count or `0x13F` as proof of electrical hardware.

## How the sign of 0x150 changes

| Vehicle with `0x13F = 1` | Car ID | Files | Positive | Negative | Zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| Audi R18 ’16 | 3334 | 2 | 6,080 | 3,187 | 6,166 |
| Toyota GR010 Hybrid ’21 | 3499 | 3 | 7,306 | 3,994 | 11,387 |
| Opel Corsa GSE Vision GT | 3577 | 2 | 16,362 | 4,088 | 3,076 |
| Xiaomi SU7 Ultra ’25 | 3599 | 1 | 10,085 | 5,104 | 4,786 |
| **Total** | | **8** | **39,833** | **16,373** | **25,415** |

| Phase on the same four cars | Positive | Negative | Zero |
| --- | ---: | ---: | ---: |
| Full throttle | 25,692 | 1 | 3,986 |
| Partial throttle | 13,044 | 1,551 | 5,179 |
| Both throttle channels at zero | 0 | 3,299 | 810 |
| Braking | 0 | 11,301 | 1,934 |
| Below 1 m/s | 302 | 80 | 4,585 |
| Inactive | 0 | 0 | 8,772 |
| Other | 795 | 141 | 149 |

**Brake threshold check.** The only negative full-throttle sample was on the GR010. The higher brake byte was 2, followed by 12 in the next packet. Requiring both brake bytes to equal zero leaves **29,669 full-throttle samples**, with 25,692 positive, 3,977 zero and **none negative**. Across all phases, all 39,833 positive readings occurred with both brake bytes at zero. Both signs occur at partial throttle, so the throttle value alone does not determine the sign.

These are packet counts from eight recordings. They do not constitute independent measurements of delivered power or recovered energy. The register keeps `0x13E` and `0x13F` uncertain and retains the existing association of `0x150` with delivery or recovery on the tested active models. No conversion to watts, kWh or battery percentage is established.

## Repeat the checks

Use the [CSV instructions and test commands](udp-timing.md#reproduce-the-result). The script reads both codes as unsigned bytes, the four wheel channels and `0x150` as little-endian binary32 values, and the car ID at `0x124`. It compares with numeric zero, counts both signs of zero together and rejects non-finite signal values. The code never assumes the two signal groups are mutually exclusive.

The [table](../evidence/powertrain-counts.csv) groups records by UTC period, packet size, car ID, codes and phase. `early` ends on 5 December and `later` starts on 10 December. `contributing_files` counts recordings per row. A single recording may occur in multiple phases. Sum packet counts across phases, never file counts. `both_nonzero` records simultaneous activity. The three `brake_zero` columns restrict each row to both brake readings exactly zero.

Assign the first matching phase in this order.

1. Inactive if bit 0 at `0x08E` is clear or any of bits 1, 2 or 6 is set.
2. Stationary if speed at `0x04C` is below 1 m/s.
3. Braking if either `0x092` or `0x13D` exceeds 2 on the 0–255 scale.
4. Coast if both `0x091` and `0x13C` equal zero. Full throttle if both equal 255.
5. Partial if `0x13C` is 1–254. Other covers the remaining combinations.

If you have a counterexample, report the observed codes, game build, vehicle, driving state and aggregate counts in [issue #1](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/1) or [issue #2](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/2). See the [contribution guide](../CONTRIBUTING.md) for privacy guidance.
