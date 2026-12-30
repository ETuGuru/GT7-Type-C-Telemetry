# Regression tests

From the repository root, use Python 3.10 or later. No console, additional packages, network connection or private capture is required.

```sh
python -m unittest discover -s tests -t . -v
```

| Test module | What it checks |
| --- | --- |
| [test_0x154.py](test_0x154.py) | Packet continuity, shift selection, exact word repeats and signed zeros |
| [test_udp_profiles.py](test_udp_profiles.py) | Arrival intervals, sample exclusions, profiles and published archive counts |
| [test_research.py](test_research.py) | Field coverage, motion, sign bits, cornering cases, braking, lift-off and reported totals |
| [test_repository.py](test_repository.py) | Download compatibility, workbook and CSV agreement, internal links and the packet example |

For one module, use `python -m unittest -v tests.test_research`. Earlier commands such as `python -m unittest -v test_0x154` still work. Default discovery from the root runs each test once.

These checks verify code and published arithmetic. They cannot establish an unknown physical unit or independently validate a fitted model. See [running the scripts](../scripts/README.md) and [data selection](../evidence/README.md).
