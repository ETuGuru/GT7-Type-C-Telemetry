# Gran Turismo 7 – Type C Telemetry Research

*368-byte UDP Packet Reverse Engineering, Field Mapping and Experimental Validation*

Independent research by **GT7 Guru Assistant**, led by E.T.uGuru. This public repository documents the telemetry protocol and reproducible evidence; it is not the GT7 Guru Assistant application.

**Register v3.28 (E45)** covers 160 training recordings and 3,402,371 packets. Of 108 fields, 97 are verified within their documented conditions, 2 are uncertain and 9 are unassigned.

## 29 December 2026 · Results from 360 recordings

**[UDP reception and lap timing](udp-timing.md)**

The median received rate was **59.942141 Hz** across 108 automated recordings and **59.942122 Hz** across all 302 eligible recordings. The lap timer advanced by exactly 30 seconds in each of 3,023 selected blocks of 1,800 packet intervals. The receiver timestamps cannot establish the exact console send rate or physics update frequency.

**[Powertrain signals at `0x13E`, `0x13F` and `0x150`](powertrain-signals.md)**

The two codes stayed fixed per car ID. With `0x13F = 1`, the signed signal at `0x150` was zero in **25,415 of 81,621** packets. All four models with this code showed both signs. The Škoda VGT had `0x13F = 0` and a varying four-wheel signal. The exact meanings of both codes remain open.

**[0x154 before and after the GT7 1.73 release date](0x154.md)**

At selected `0→1` transitions of flag bit 3, `0x154` repeated the preceding 32-bit value in **0 of 793** events through 5 December and **23,790 of 23,790** from 10 December. Capture dates alone cannot identify the cause of the change.

The extended archive includes the 160 recordings used for the register. [Recheck UDP and powertrain counts](test_udp_profiles.py) or [analyse your own decoded captures](check_udp_profiles.py).

## Help us validate the protocol

Independent experiments and counterexamples from GT7 players, telemetry developers and researchers are welcome. You can start with one car and a short, controlled Type C capture; the full private dataset is not needed.

- [0x13E — powertrain profile across vehicle types](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/1)
- [0x13F — auxiliary powertrain system attribute](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/2)
- [0x154 — normalized driving torque at partial throttle and on overrun](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/3)

Read the [contribution guide](CONTRIBUTING.md) for test design, required metadata and responsible sharing. To reproduce an existing result without recording a new session, see the public 0x168 experiment below.

## Field register and evidence

An experimental field map of the **368-byte Type C telemetry packet** from Gran Turismo 7. The map covers all 108 scalar entries at offsets `0x000–0x16F`, including fields whose meaning is still unknown. Offsets refer to a decrypted packet. The Type C extension starts at `0x158`. Earlier offsets are included so readers can interpret a complete capture.

**Field register 3.28, 24 December 2026.** The earlier local dataset contained 492,411 packets from 64 recordings and 11 identified car models. E.T.uGuru designed the tests, drove the cars, changed the setups and recorded the telemetry. AI assisted with the numerical analysis, comparison of hypotheses and writing.

[Download the v3.28 Excel field register](https://github.com/ETuGuru/GT7-Type-C-Telemetry/raw/refs/heads/main/GT7-Type-C-Telemetry.xlsx)

| File | Contents |
| --- | --- |
| [fields.csv](fields.csv) | The 108 fields in packet order, with data types, units, evidence and limits. Byte ranges are inclusive. Multibyte numbers use little-endian order. |
| [flags.csv](flags.csv) | The 16 bits of the unsigned flag word at `0x08E-0x08F`. Multiple flags can be set at once. |
| [codes.csv](codes.csv) | A guide to gear codes, surfaces, wheels, transmission states, controls and special values. |
| [categories.csv](categories.csv) | Seven ASCII vehicle category codes, with examples and local packet counts. The fourth byte is the NUL terminator for the documented codes. |

**Verified** (97 fields) means the evidence supports the stated meaning under the conditions described in that row. **Uncertain** (2) means an essential part of the interpretation remains open. **Unassigned** (9) means the function is unknown. The field map reports confidence in the unit separately. References such as E39 identify project experiments. Wheel labels are relative to the driver: FL = front left, FR = front right, RL = rear left and RR = rear right.

## E45 · Checks on 160 training recordings

This separate series covers 3,402,371 Type C packets from eight car models. The final 32 recordings account for 822,256 of those packets.

| Field | Observation | Interpretation |
| --- | --- | --- |
| `0x13E` | Zero in every packet. Earlier tests and reference captures include codes 0, 2 and 9. | Associated with the profile at `0x140–0x14F`. The motor count hypothesis remains unproven. |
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

[Counts by car](0x154-by-car.csv) · [Local replication script](check_0x154.py) · [Synthetic tests](test_0x154.py) · [Report a counterexample](https://github.com/ETuGuru/GT7-Type-C-Telemetry/issues/3)

## Three findings to reproduce

### 0x168 · Left-front steering angle and wheelbase reference

Let θ be the left-front wheel angle in radians at `0x160`. For the cars and setups tested, the signal at `0x168` follows **L(θ) = A + B sin(θ) + C cos(θ)**. The coefficients are fitted per configuration. L(0) agrees with the nominal wheelbase where a model-specific reference was available. Front toe can leave a nonzero wheel angle with the steering wheel centred. The two geometric points used internally by the game remain unidentified.

The [CSV excerpt](rsr-0x168.csv) contains two measured channels from two Porsche 911 RSR (991) ’17 captures, CarID 3311. Within each recording we selected records with that ID and flag bit 0 set, retaining every sixteenth qualifying record in acquisition order. The record index starts at one. Bit 0 here is a sample selection condition. The calibration run spans about 0.546 rad of steering angle. The second run covers a narrower interval of about 0.00846 rad.

With Python 3 and NumPy installed, run `python check_0x168.py` from this repository. The [script](check_0x168.py) fits 2,434 samples on the first run and applies the same coefficients to 113 samples on the second. Expected validation RMSE is approximately **7.70 × 10⁻⁸ m**. This residual measures agreement between two digital telemetry channels. It does not measure the physical accuracy of wheelbase to that precision.

### 0x140–0x14F · Wheel assignment on the Škoda Vision Gran Turismo

The four signed floats at `0x140`, `0x144`, `0x148` and `0x14C` correspond to **FL, FR, RL and RR** on the tested Škoda. E41 compared all 24 wheel permutations and seven time alignments in 43 coast episodes across eight qualifying sessions (1,710 samples). In first gear above 70 km/h, after at least 30 samples with both pedals released, the left/right magnitude ratios agreed best with the angular speeds of the corresponding wheels one packet earlier. A public Corvette CX.R recording supported the front pair independently. Physical quantity and units remain open. [Corvette replay used for comparison](https://github.com/zetetos/gt-telemetry/blob/96007fc0a1f25ab4bcefe7007e4dca81166667a1/data/replays/demo.gtz)

### 0x08C · Eighth gear A/B/A on the Giulia GTAm

For the Giulia GTAm ’20, CarID 3411, T3 setup and metric HUD, changing eighth gear from **1.018 → 1.100 → 1.018** produced stable readings of **301 → 281 → 301**. The driver kept the final drive setting fixed. The first seven transmitted ratios were identical. We read 281 throughout 715 stationary packets in B, and 301 at rest after the return to A. The simple inverse-ratio prediction from the first point rounds to 279 at B. The game's general speed formula remains open.

## Community references

The public discussions below predate these experiments and describe the packet extensions, the left-wheelbase interpretation and observations on the four-component signal. Our contribution is the controlled comparison and its stated scope. The local capture series contains five of the seven documented vehicle categories and four of the six documented surface letters.

- [Discussion of the Type C extension, steering, surfaces and categories](https://github.com/Nenkai/PDTools/issues/18)
- [Earlier discussion of propulsion signals](https://github.com/Nenkai/PDTools/issues/14)
