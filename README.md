# Gran Turismo 7 – Type C Telemetry Research

A field guide to the **368-byte Type C UDP packet** from Gran Turismo 7. Use it to read a decoded packet, check what each signal means and reproduce the measurements behind the field register.

[Download the Excel register](https://github.com/ETuGuru/GT7-Type-C-Telemetry/raw/refs/heads/main/register/GT7-Type-C-Telemetry.xlsx) · [Browse all 108 fields](register/fields.csv) · [What changed](CHANGELOG.md)

## Start here

| I want to… | Start with |
| --- | --- |
| Read my first packet | [Packet layout, offsets and a Python example](docs/README.md) |
| Look up a field or status bit | [Register](register/README.md) · [16 flags](register/flags.csv) · [Codes](register/codes.csv) · [Categories](register/categories.csv) |
| Understand a measurement | [Studies by question](research/README.md) · [Public data](evidence/README.md) |
| Check a result locally | [Scripts and input format](scripts/README.md) · [Test suite](tests/README.md) |
| Report a counterexample | [Open questions](#help-us-validate-the-protocol) · [Contribution guide](CONTRIBUTING.md) |

## Field register and evidence

**Version 3.28** covers 108 entries from `0x000` to `0x16F`. The 16 bits at `0x08E–0x08F` belong to one field. The [reference series](research/reference-checks.md) contains 3,402,371 packets from 160 recordings. Evidence was revised on 30 December 2026.

| Status | Fields | How to use them |
| --- | ---: | --- |
| Verified | 97 | Check the tested vehicles, conditions and unit confidence in the row. |
| Uncertain | 2 | Preserve both profile bytes, `0x13E` and `0x13F`. Their physical meanings remain open. |
| Unassigned | 9 | Keep the raw data. A zero in a particular recording cannot identify a field. |

<a name="30-december-2026--powertrain-and-driveline-evidence"></a>
<a name="29-december-2026--results-from-360-recordings"></a>

## What the measurements show

| Question | Finding | Limit |
| --- | --- | --- |
| [Which cars activate the powertrain channels?](research/powertrain-20.md) | 13 of 20 targeted cars showed activity between `0x140` and `0x150`. All 264 setup runs had zero activity there. | 238 runs were rechecked directly. The other 26 used summaries. |
| [Can zero carry a sign?](research/powertrain-20.md#code-4-and-the-sign-of-zero) | Both front zero signs followed the pedal rule in 9,864 of 9,891 packets. | Three cars with code 4. No new status flag was identified. |
| [Why does `0x150` drop to zero in turns?](research/cornering.md) | A speed and heading-rate model accounted for 65 zeros, including 24 at full throttle. | All 65 came from two earlier GR010 and R18 recordings. |
| [What does `0x154` track?](research/driveline.md) | At steady full throttle, normalized torque fit better than normalized power in 78 of 78 recordings. | Four configurations. The physical location and absolute torque outside this range remain open. |
| [Does zero throttle confirm lift-off?](research/throttle-zero.md) | The 4C sent two zero bytes in 81 selected samples with small positive trigger inputs. | The 911 RSR had no synchronized controller log. |

The studies reuse recordings. Packet counts measure coverage and cannot be added to count independent trials. See [timing and reception](research/udp-timing.md) for the distinction between packet arrival and game time.

### Reference experiments

- <a name="e45--checks-on-160-training-recordings"></a>[E45 · Checks on 160 training recordings](research/reference-checks.md#e45--checks-on-160-training-recordings)
- <a name="0x154--normalized-driving-torque"></a>[0x154 · Normalized driving torque](research/reference-checks.md#0x154--normalized-driving-torque)
- <a name="0x154--timing-around-the-173-release"></a>[0x154 · Timing around the 1.73 release](research/reference-checks.md#0x154--timing-around-the-173-release)
- <a name="three-findings-to-reproduce"></a>[Three findings to reproduce](research/reference-checks.md#three-findings-to-reproduce)
- <a name="0x168--left-front-steering-angle-and-wheelbase-reference"></a>[0x168 · Left-front steering angle and wheelbase reference](research/reference-checks.md#0x168--left-front-steering-angle-and-wheelbase-reference)
- <a name="0x1400x14f--wheel-assignment-on-the-škoda-vision-gran-turismo"></a>[0x140–0x14F · Wheel assignment on the Škoda Vision Gran Turismo](research/reference-checks.md#0x1400x14f--wheel-assignment-on-the-škoda-vision-gran-turismo)
- <a name="0x08c--eighth-gear-aba-on-the-giulia-gtam"></a>[0x08C · Eighth gear A/B/A on the Giulia GTAm](research/reference-checks.md#0x08c--eighth-gear-aba-on-the-giulia-gtam)
- <a name="community-references"></a>[Community references](research/reference-checks.md#community-references)

## Run a first check

With Python 3.10 or later, run these commands from the repository root. Both work offline with the standard library and the public files.

```sh
python scripts/check_research.py
python -m unittest discover -s tests -t . -v
```

The first command checks 77 selected examples. The second runs the regression suite. The [replication guide](evidence/README.md) explains what can be checked without private recordings.

## Help us validate the protocol

| Open question | Most useful independent observation |
| --- | --- |
| [#1 · What does profile code `0x13E` encode?](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/1) | Another code 4 car, preserving the original zero sign bits. |
| [#2 · What does `0x13F` identify?](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/2) | A fixed-setup run with an independent reference for auxiliary activity. |
| [#3 · What does `0x154` measure outside full load?](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/3) | Matched partial-throttle, lift-off and braking runs with confirmed inputs. |

Share only authorized, sanitized results. Include negative findings and the conditions under which they occurred.

## About this project

Independent research by **E.T.uGuru** for GT7 Guru Assistant. AI assisted with analysis and writing. The public material covers protocol research and replication. The application, private recordings and training data are separate. See [experiment references and community sources](research/reference-checks.md#community-references).

Earlier download URLs and command names remain available. Use the folders above for current documentation and development.
