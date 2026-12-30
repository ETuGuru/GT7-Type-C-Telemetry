# Contributing to GT7 Type C Telemetry Research

Thank you for helping independently validate the Gran Turismo 7 UDP telemetry field map. This repository covers the public research of GT7 Guru Assistant. The application, models and private training data are separate.

## Ways to contribute

- Reproduce a documented experiment, even if the outcome is negative.
- Investigate an open decoding question or report a counterexample.
- Improve the field map, documentation or public reproducibility scripts.
- Share a small, authorized and sanitized sample with enough metadata to reproduce a result.

Check the [open issues](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues), [README](README.md) and [field register](register/fields.csv) before starting. Use an existing issue where possible.

## Report an experiment

| Item | Information |
| --- | --- |
| Protocol | GT7 version, request type C, packet size (368 bytes), decrypted offset, data type and byte order |
| Vehicle | Car name and CarID if known, powertrain and actual setup, assists and tyres relevant to the hypothesis |
| Session | Circuit, session type, test conditions, commands and phase, weather only if independently observed, with source and validity interval |
| Acquisition | Capture duration, timestamps or packet IDs, decoder version, sample count, gaps or duplicates and filtering rules |
| Experiment | Hypothesis, controlled variable, baseline, comparison and repeat runs (A/B or A/B/A where practical) |
| Results | Representative values, units, sign, error/uncertainty, counterexamples and scope, a small public example or reproducible script when available |

Missing data are not zero. Distinguish a directly transmitted signal from a derived value and a hypothesis from a verified field. Document negative values, outliers, and failed replications rather than clipping or silently dropping them.

Prefer independent sessions and cars. Thousands of consecutive packets from a single run do not constitute thousands of independent experiments. Keep the original data intact locally and explain any processing steps.

## Data and privacy

Only submit content that you have permission to publish. Do not post private telemetry collections, personal information, IP addresses, credentials or other identifying network metadata. A minimal excerpt with relevant offset values and context is usually enough. If you cannot share a capture, provide an anonymized numerical summary and reproducible analysis instead.

## Proposing a field-map change

Open an issue or pull request identifying the exact offset and current register version. Include the proposed data type, semantics, units, evidence, applicability and remaining uncertainties. Update affected documentation consistently. Do not silently relabel uncertain or unassigned fields as verified. Open focused, evidence-backed pull requests and include test commands and expected results where applicable.

## Where to make changes

- Update [register tables and workbook](register/README.md) together. Preserve the byte-identical copies at the repository root for older download links. The same applies to the four [reference datasets](evidence/README.md#reference-datasets).
- Place protocol guidance in [docs](docs/README.md), studies in [research](research/README.md) and sanitized tables in [evidence](evidence/README.md). Link each claim to its selection and denominator.
- Put implementations in [scripts](scripts/README.md) and regression cases in [tests](tests/README.md). Root scripts support older commands. Run `python -m unittest discover -s tests -t . -v` from the repository root and document material changes in the [change log](CHANGELOG.md).

## Scope of current research

Register v3.28 classifies 97 of 108 entries as verified under the conditions recorded, two as uncertain, and nine as unassigned. The 0x154 torque interpretation is verified at stabilized full throttle in the four [E45 reference configurations](research/reference-checks.md#0x154--normalized-driving-torque). Partial throttle, overrun and exact driveline location remain research questions. Circuit air temperature, track temperature and wind are not established direct channels. Report observed weather separately rather than assuming an unidentified field has that meaning.

## Reproducing the 30 December studies

Start with the [public checks and selection rules](evidence/README.md). For signed zeros, include the original 32-bit words. For the GR010 and R18 turn model, retain at least two preceding packets and report speed, heading rate, surfaces and the current pedals. For throttle tests, distinguish a synchronized command log from an indicated zero. Specify whether the analog trigger and digital button can vary independently.

Keep the original thresholds fixed for an independent replication. Label any refit and report the original result alongside it. The [driveline model](research/driveline.md) is a research comparison. Its coefficients, physical location and absolute energy split remain open.

Independent replication and constructive disagreement are welcome.
