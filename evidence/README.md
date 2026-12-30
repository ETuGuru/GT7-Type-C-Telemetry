# Public evidence and replication guide

**30 December 2026** · [Research overview](../README.md) · [Register](../register/fields.csv) · [Flag word](../register/flags.csv) · [Code definitions](../register/codes.csv)

All files use UTF-8, comma separators and a decimal point. Empty cells indicate unavailable or inapplicable measurements. Zero is observed. Packet counts measure coverage. Treat the recording, vehicle and test design as the units of replication. The studies reuse data and apply different filters.

| Data | One row represents | What can be checked |
| --- | --- | --- |
| [cars.csv](cars.csv) | One short Suzuka run per car | Activity, signs of Y, S range, selected pedal phases and number of braking stretches |
| [setup-runs.csv](setup-runs.csv) | One car ID across the 264 setup runs | 238 direct rechecks and 26 summary-only runs. The latter lack signed-zero counts |
| [zero-signs.csv](zero-signs.csv) | One car with code 4 | Agreement with the pedal rule and left/right disagreements |
| [wheel-ratios.csv](wheel-ratios.csv) | One axle of a 9/0 car | Separate peak magnitudes and coast matches at −2, −1, 0, +1 and +2 steps |
| [corner-runs.csv](corner-runs.csv) | One calibration or historical run | Thresholds, full denominators, signs, errors, stricter selection and flag counts |
| [corner-examples.csv](corner-examples.csv) | One selected example without a timestamp or packet ID | Recompute the heading index and zero classification from numeric inputs. The examples deliberately include all zeros |
| [corner-full-episodes.csv](corner-full-episodes.csv) | One consecutive full-throttle zero episode | Duration in packets, range of R and neighbouring R values |
| [shift-response.csv](shift-response.csv) | One vehicle and track | Joint motion scores, event wins, count of residuals surviving the tested corrections and ΔS reconstruction gains |
| [full-load.csv](full-load.csv) | One vehicle, track and event type | Level and step-change RMSE for separate and symmetric coefficients |
| [crossings.csv](crossings.csv) | A reconstruction method and direction | First crossings and timing error. The `both` rows already include opening and closing |
| [closed-throttle.csv](closed-throttle.csv) | A vehicle, track, phase and coefficient constraint | Sign counts, upper residual group and MAE for negative S. Select one model before pooling |
| [trigger.csv](trigger.csv) | One stable submitted R2 value | Most frequent indicated byte and counts on excluded files |
| [trigger-detection.csv](trigger-detection.csv) | A controller dataset and stability filter | Detection of the upper response. The same-code rows are subsets of the corresponding all rows |
| [coast.csv](coast.csv) | One car ID in the 254-file search | Successive low-turning screens, eligible points in short runs and longer stretches |

Q denotes the four wheel channels, Y is `0x150` and S is `0x154`. MAE means mean absolute error and RMSE means root mean square error. A negative percentage change in error indicates improvement. In the shift table, gain is a reduction in error relative to a baseline. Units are explicit in the column names. A blank comparison threshold means that no zero occurred in that run.

## Reference datasets

| Data | One row represents | What can be checked |
| --- | --- | --- |
| [rsr-0x168.csv](rsr-0x168.csv) | A steering and geometry sample from one of two runs | [Fit and validation on the 911 RSR](../research/reference-checks.md#0x168--left-front-steering-angle-and-wheelbase-reference) |
| [udp-rates.csv](udp-rates.csv) | A recording in the 360-file archive | [Eligibility, arrival rates and lap timer](../research/udp-timing.md) |
| [powertrain-counts.csv](powertrain-counts.csv) | A period, packet size, car, profile and phase | [Earlier profile and activity counts](../research/powertrain-signals.md) |
| [0x154-by-car.csv](0x154-by-car.csv) | A car and recording period | [Repeat counts at transmission state changes](../research/0x154.md) |

These four files also remain at their original download addresses. For the meaning of experiment labels and symbols, see the [glossary](../docs/glossary.md).

## Run locally

From the repository root, using Python 3.10 or later, the following commands use only the standard library.

```sh
python scripts/check_research.py
python -m unittest discover -s tests -t . -v
```

The first command checks 77 examples including 65 zeros and 24 at full throttle. The tests also check register integrity, aggregate totals, wheel ratios, sign transitions, detection counts and input handling. The separate [steering fit](../scripts/check_0x168.py) requires NumPy.

**Scope of reproduction.** The tables allow independent checks of the stated counts, comparisons and selected formula outputs. They do not include private recordings, command logs or fitted vehicle maps. The aggregate tests cannot independently refit the driveline models or reproduce the complete acquisition. See the [powertrain](../research/powertrain-20.md), [cornering](../research/cornering.md), [driveline](../research/driveline.md) and [input](../research/throttle-zero.md) notes for conditions and counterexamples.

## Check another decoded recording

Use one local CSV per session in the [same input format as the timing script](../research/udp-timing.md#reproduce-the-result). Columns `rx_s` and `payload_hex` contain a monotonic receive time in seconds and a decoded 368-byte Type C packet in hexadecimal. Keep arrival order. Trim to the intended driving window if comparing with the short tests. A decimal float export alone can lose signed zeros.

```sh
python scripts/check_research.py session.csv
```

The script reports aggregate JSON by recording, positive car ID and code pair. It rejects malformed packets and non-finite signal values. Presence covers every supplied packet with a positive car ID. For code 4, `both_right` requires the exact two predicted zero words. The turn test applies only to IDs 3499 and 3334. It resets history at gaps, duplicate or reversed IDs, vehicle or profile changes, non-increasing receive times and intervals over 250 ms. It needs three actual consecutive packets to read surfaces two steps back.

For the primary turn count the last two packets must pass the flag and surface screen. The strict count additionally requires a clean third packet, a common lap and position changes in both intervals. A missing group of output counters means no eligible comparison. Keep the original raw readings when the model disagrees. Local checks make no network requests.

To share a replication, follow [CONTRIBUTING.md](../CONTRIBUTING.md) and include unsuccessful cases, controller type and whether an actual input log was available.
