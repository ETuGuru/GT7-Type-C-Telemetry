# Type C field register

**Version 3.28** · Evidence revised 30 December 2026 · [Read a packet](../docs/README.md) · [Research](../research/README.md)

[Download the Excel workbook](https://github.com/ETuGuru/GT7-Type-C-Telemetry/raw/refs/heads/main/register/GT7-Type-C-Telemetry.xlsx) or use the four UTF-8 tables below. The workbook sheets contain the same rows as the CSV files.

| Sheet | Rows | Use |
| --- | ---: | --- |
| [Fields](fields.csv) | 108 | Locate a value by offset, type, unit, confidence, evidence and limitations. |
| [Flags](flags.csv) | 16 | Read individual bits in the single word at `0x08E–0x08F`. |
| [Codes](codes.csv) | 103 | Interpret observed values for gears, controls, surfaces, transmission and propulsion. |
| [Categories](categories.csv) | 7 | Match four-byte category codes and vehicle examples. |

## Read a row

The offsets include both endpoints. `type_le` describes the little-endian representation. `component` identifies a coordinate or wheel where relevant. Check `status` and `unit_status` separately. A verified association can still have an unknown physical scale.

**97 fields** are verified under their stated conditions. Two configuration bytes remain uncertain, [`0x13E`](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/1) and [`0x13F`](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/2). Nine fields remain unassigned. The flags have their own confidence ratings and do not increase the field count.

For example, the `0x154` row supports a torque ratio at steady full throttle in [four configurations](../research/reference-checks.md#0x154--normalized-driving-torque). The [transient model](../research/driveline.md) remains experimental. Preserve negative values and readings above one.

See the [glossary](../docs/glossary.md) for experiment references. The files with the same names at the repository root preserve earlier download links. The [test suite](../tests/README.md) checks that each pair is byte-identical.
