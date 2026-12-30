# How to read the evidence

[Packet guide](README.md) · [Register](../register/README.md) · [Studies](../research/README.md)

## Experiment references

Labels beginning with E identify project experiments. Their numbers are independent of byte offsets, GT7 versions and GitHub issue numbers.

| Label | What it refers to | Where to check |
| --- | --- | --- |
| E13 | Synchronized comparison of the Audi boost gauge and `0x050` | [Field table](../register/fields.csv) |
| E14 and E31 | Transmission state, flag bit 3, engine rpm and wheel motion | [Flags](../register/flags.csv) and [timing study](../research/0x154.md) |
| E23 | Earlier activity counts for `0x150` on Toyota, Audi, Opel and Xiaomi | [Powertrain archive](../research/powertrain-signals.md) |
| E41 | Assignment of the four wheel channels on the Škoda and comparison with other profiles | [Wheel assignment](../research/reference-checks.md#0x1400x14f--wheel-assignment-on-the-škoda-vision-gran-turismo) |
| E45 | Register v3.28 validation on 160 recordings from eight models, including a narrower torque comparison | [Reference checks](../research/reference-checks.md) |

Other experiment numbers index the observation described in the row’s evidence column. The public tables summarize selected checks. The complete private experiment log is outside this repository.

## Signals and units

| Symbol or term | Meaning in these studies |
| --- | --- |
| `0x` | Hexadecimal notation. An offset identifies a byte position in a decoded packet. |
| `9/0`, `4/1` and similar pairs | Decimal values of `0x13E` followed by `0x13F`. A slash separates two bytes. |
| Q | Four signed wheel channels from `0x140` through `0x14F`. |
| Y | Signed signal at `0x150`. Its physical unit remains undetermined. |
| S | Unclipped value at `0x154`. A negative sign alone cannot distinguish engine braking from other contributions. |
| B | Raw `0x050` in the driveline comparison. |
| U | Indicated throttle when `0x091` and `0x13C` agree in the small-input study. |
| L | First return of the transmission state to 1 in the shift study. In the cornering study L means the speed envelope. |
| H | Heading-rate scale in the cornering study. In the driveline equation H is a separate fitted coefficient. |
| K | Fitted response to motion per rpm increment in the driveline study. It has no established conversion to kg·m². |
| MAE and RMSE | Mean absolute error and root mean square error. Both use the measured signal’s scale unless a normalization is stated. |

A packet is one observation. An episode groups consecutive qualifying observations. A recording can contain many episodes. Conditions overlap across studies, so use each table’s denominator. A blank is unavailable or inapplicable. Both +0 and −0 are numerical zeros.
