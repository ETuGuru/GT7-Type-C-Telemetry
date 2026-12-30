# Change log

[Overview](README.md) · [Register](register/README.md) · [Research](research/README.md) · [Open questions](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues)

Dates describe publication. They do not identify when a change in GT7 took effect. The field register remains at **v3.28**.

## 30 December 2026

### Finding and reproducing a result

- Added a [guide to reading decoded packets](docs/README.md), a [glossary](docs/glossary.md) and a [study index](research/README.md).
- Grouped the [register](register/README.md), [public data](evidence/README.md), [scripts](scripts/README.md) and [tests](tests/README.md) by purpose. Earlier download links and commands still work in a checkout.
- Added checks for matching downloads, Excel and CSV agreement, documentation links and the example packet reader.

### Evidence revision

The [register update](https://github.com/ETuGuru/GT7-Type-C-Telemetry/commit/5cd10f8) revised 12 field rows, 15 code entries and notes on bits 3, 10 and 11. No additional status bit was identified. The totals remain 97 verified within scope, 2 uncertain and 9 unassigned.

| Observation | Evidence and scope |
| --- | --- |
| 13 of 20 targeted cars activated one or more channels from `0x140` through `0x150`. All 264 setup runs had profile 0/0 and varying `0x154`. | [Profiles and selection](research/powertrain-20.md) · [Setup runs](evidence/setup-runs.csv) |
| The code 4 pedal rule matched both front signs in 9,864/9,891 packets. In three 9/0 cars, 490/490 selected axle ratios matched wheel speeds one packet earlier. | [Signed zeros](evidence/zero-signs.csv) · [Ratios](evidence/wheel-ratios.csv) |
| The GR010 and R18 model accounted for 65 zeros among 16,799 selected samples. The 24 at full throttle formed 11 episodes. | [Turn model](research/cornering.md) · [Episodes](evidence/corner-full-episodes.csv) |
| The 4C and 911 RSR reconstruction located 2,016 of 2,060 first sign crossings exactly and 2,059 within one packet. The energy split remains open. | [Driveline model](research/driveline.md) · [Crossings](evidence/crossings.csv) |
| Both throttle bytes read zero at 81/81 selected stable positive 4C trigger inputs in codes 1–3. The 911 RSR lacked a synchronized input log. | [Indicated zero](research/throttle-zero.md) · [Trigger counts](evidence/trigger.csv) |

## 29 December 2026

The 360-recording archive includes the 160 recordings used for the register. Each study applies its own eligibility criteria.

- [Reception and lap timing](research/udp-timing.md) measured a median of 59.942141 Hz in 108 automated recordings and 59.942122 Hz across all 302 eligible recordings. The timer advanced exactly 30 seconds in 3,023 selected blocks of 1,800 intervals. The internal physics rate remains unknown.
- [Powertrain profiles](research/powertrain-signals.md) were stable per car ID in the earlier archive. With `0x13F = 1`, `0x150` was zero in 25,415 of 81,621 packets.
- [Transmission timing](research/0x154.md) showed exact repeats at selected rising edges of bit 3 in 0/793 earlier events and 23,790/23,790 later events. Recording dates alone cannot establish the cause.

## 24 December 2026

[Register v3.28](https://github.com/ETuGuru/GT7-Type-C-Telemetry/commit/790c3ca) documented 3,402,371 packets from 160 recordings. The [steady full-throttle comparison](research/reference-checks.md#0x154--normalized-driving-torque) used 78 eligible recordings across four configurations. The [contribution guide](CONTRIBUTING.md) explains how to report independent checks.

## 5 December 2026

Published the [first field map and steering experiment](https://github.com/ETuGuru/GT7-Type-C-Telemetry/commit/8dc02ea), English tables and [Excel workbook](https://github.com/ETuGuru/GT7-Type-C-Telemetry/commit/1eddb84). The [reference checks](research/reference-checks.md) preserve the experimental context.
