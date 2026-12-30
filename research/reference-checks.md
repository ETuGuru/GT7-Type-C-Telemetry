# Reference experiments for the Type C register

[Research index](README.md) · [Experiment glossary](../docs/glossary.md) · [Data](../evidence/README.md) · [Run the checks](../scripts/README.md)

**Field register 3.28, 24 December 2026. Evidence revised 30 December 2026.** The earlier local dataset contained 492,411 packets from 64 recordings and 11 identified car models. E.T.uGuru designed the tests, drove the cars, changed the setups and recorded the telemetry. The later studies also include automated runs, identified in each comparison. AI assisted with the numerical analysis, comparison of hypotheses and writing.

## E45 · Checks on 160 training recordings

This separate series covers 3,402,371 Type C packets from eight car models. The final 32 recordings account for 822,256 of those packets.

| Field | Observation | Interpretation |
| --- | --- | --- |
| `0x13E` | Zero in every E45 packet. The [later 20-car test](powertrain-20.md) directly observed 0, 2, 4 and 9. | Associated with the profile at `0x140–0x14F`. The individual bits and hardware meaning remain open. |
| `0x13F` | Zero in every packet. In earlier tests the value could remain 1 while `0x150` was zero. | Possible auxiliary system attribute. The code alone cannot distinguish electrical and pneumatic systems. |
| `0x093` and eight fields across `0x0D4–0x0F3` | Zero in every packet. | All nine functions remain unassigned. |
| `0x038`, `0x04C` | Maximum absolute discrepancies below 0.000025 m and 0.00491 m/s respectively. | Signed distance to the road plane and magnitude of local longitudinal speed. |
| `0x0F4`, `0x0F8`, `0x0FC` | All three identities held across the series. | The first two values sum to one. The second matches bit 3 of `0x08E`. The third equals engine RPM times the second. |
| `0x160`, `0x168` | Seven recordings for per-car calibration and 149 for evaluation. Four Alpine recordings held aside. Maximum residual below 0.00000026 m across 3,136,658 evaluation points. | The left-front angle and longitudinal geometric reference follow the relationship described below. |

### 0x154 · Normalized driving torque

At steady full throttle, the normalized torque curve fit the signal better than normalized power in **78 of 78 eligible recordings**. Pooled root mean square error over 243,528 samples was 2.11 versus 7.26 percentage points, without fitted rescaling. The four digitized ECU curves covered the 911 RSR (20 recordings), Mégane Gr.4 (13), GT-R Gr.4 (28) and Giulia GTAm T3 (17). The last two cars had different nominal peaks in the screenshots and historical records. The 50 stock Giulia recordings and final 32 recordings were excluded from the ECU comparison.

The verified interpretation applies to this operating range and these configurations. Multiplying the signal by the actual setup’s peak torque gives an **estimate in Nm**. Preserve negative values and values above one. The exact point in the driveline and the scaling at partial throttle, on overrun, in transients and on other powertrains remain unresolved.

### 0x154 · Timing around the 1.73 release

The [timing study](0x154.md) compares both directions of the state change, checks the Giulia GTAm and 911 RSR in both periods, and reports a historical two-sample predictor that failed on the later recordings. The transition counts describe the exported signal. The internal order of the torque calculation remains open.

Keep capture periods separate when analysing shifts. Preserve the original packet alignment. The result gives no basis for shifting the entire channel by one sample or changing the model time base.

[Counts by car](../evidence/0x154-by-car.csv) · [Local replication script](../scripts/check_0x154.py) · [Synthetic tests](../tests/test_0x154.py) · [Report a counterexample](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/3)

## Three findings to reproduce

### 0x168 · Left-front steering angle and wheelbase reference

Let θ be the left-front wheel angle in radians at `0x160`. For the cars and setups tested, the signal at `0x168` follows **L(θ) = A + B sin(θ) + C cos(θ)**. The coefficients are fitted per configuration. L(0) agrees with the nominal wheelbase where a model-specific reference was available. Front toe can leave a nonzero wheel angle with the steering wheel centred. The two geometric points used internally by the game remain unidentified.

The [CSV excerpt](../evidence/rsr-0x168.csv) contains two measured channels from two Porsche 911 RSR (991) ’17 captures, CarID 3311. Within each recording we selected records with that ID and flag bit 0 set, retaining every sixteenth qualifying record in acquisition order. The record index starts at one. Bit 0 here is a sample selection condition. The calibration run spans about 0.546 rad of steering angle. The second run covers a narrower interval of about 0.00846 rad.

With Python 3 and NumPy installed, run `python scripts/check_0x168.py` from this repository. The [script](../scripts/check_0x168.py) fits 2,434 samples on the first run and applies the same coefficients to 113 samples on the second. Expected validation RMSE is approximately **7.70 × 10⁻⁸ m**. This residual measures agreement between two digital telemetry channels. It does not measure the physical accuracy of wheelbase to that precision.

### 0x140–0x14F · Wheel assignment on the Škoda Vision Gran Turismo

The four signed floats at `0x140`, `0x144`, `0x148` and `0x14C` correspond to **FL, FR, RL and RR** on the tested Škoda. E41 compared all 24 wheel permutations and seven time alignments in 43 coast episodes across eight qualifying sessions (1,710 samples). In first gear above 70 km/h, after at least 30 samples with both pedals released, the left/right magnitude ratios agreed best with the angular speeds of the corresponding wheels one packet earlier. A public Corvette CX.R recording supported the front pair independently. Physical quantity and units remain open. [Corvette replay used for comparison](https://github.com/zetetos/gt-telemetry/blob/96007fc0a1f25ab4bcefe7007e4dca81166667a1/data/replays/demo.gtz)

### 0x08C · Eighth gear A/B/A on the Giulia GTAm

For the Giulia GTAm ’20, CarID 3411, T3 setup and metric HUD, changing eighth gear from **1.018 → 1.100 → 1.018** produced stable readings of **301 → 281 → 301**. The driver kept the final drive setting fixed. The first seven transmitted ratios were identical. We read 281 throughout 715 stationary packets in B, and 301 at rest after the return to A. The simple inverse-ratio prediction from the first point rounds to 279 at B. The game's general speed formula remains open.

## Community references

The public discussions below predate these experiments and describe the packet extensions, the left-wheelbase interpretation and observations on the four-component signal. Our contribution is the controlled comparison and its stated scope. The local capture series contains five of the seven documented vehicle categories and four of the six documented surface letters.

- [Discussion of the Type C extension, steering, surfaces and categories](https://github.com/Nenkai/PDTools/issues/18)
- [Earlier discussion of propulsion signals](https://github.com/Nenkai/PDTools/issues/14)
