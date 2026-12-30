# Run the checks

Use Python 3.10 or later from the repository root. The scripts process local files offline. Only the steering fit requires NumPy.

## With the published data

```sh
python scripts/check_research.py
python -m unittest discover -s tests -t . -v
```

The [cornering check](check_research.py) recalculates the heading index for 77 selected examples. Expect 65 zeros including 24 at full throttle. Use the [run totals](../evidence/corner-runs.csv) for the full selection. The [tests](../tests/README.md) also check the register and aggregate counts.

If NumPy is installed, run `python scripts/check_0x168.py`. The [steering fit](check_0x168.py) estimates three coefficients on 2,434 samples and checks 113 other samples. Expected validation RMSE is about 7.70 × 10⁻⁸ m. It measures agreement between channels.

## With your own decoded packets

Supply one UTF-8 CSV per recording, in arrival order, with the header `rx_s,payload_hex`. Use monotonic receive time in seconds and the full decoded packet as hexadecimal text. The [packet guide](../docs/README.md) shows how to check the length and signature. Keep the original timestamps and packet IDs.

| Command | Output and scope |
| --- | --- |
| `python scripts/check_udp_profiles.py session.csv` | [Reception statistics and profile counts](check_udp_profiles.py). The [timing study](../research/udp-timing.md#reproduce-the-result) explains supported sizes and exclusions. |
| `python scripts/check_0x154.py session.csv` | [Transmission edge and repeat counts](check_0x154.py). Apply the [event filters](../research/0x154.md#filters-and-output) before comparing periods. |
| `python scripts/check_research.py session.csv` | [Signed zeros and the GR010/R18 turn model](check_research.py). Requires decoded 368-byte Type C packets. |

The old commands at the repository root still work in a checkout. Keep the project folders together. The public CSVs support numerical comparisons. Repeating the full acquisition or fitting the vehicle-specific driveline maps requires independent recordings.
