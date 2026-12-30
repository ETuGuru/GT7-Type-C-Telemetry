# Powertrain profiles across 20 cars and 264 setup runs

[Research index](README.md) · [Experiment glossary](../docs/glossary.md) · [Data](../evidence/README.md) · [Run the checks](../scripts/README.md)

**30 December 2026** · [Field register](../register/fields.csv) · [Vehicle measurements](../evidence/cars.csv) · [Setup campaign](../evidence/setup-runs.csv) · [Earlier archive](powertrain-signals.md)

**Thirteen of the 20 cars showed a numerically active channel between `0x140` and `0x150`.** The 264 setup runs cover 14 models, all with the two configuration bytes at zero and the five channels numerically zero. The neighbouring field `0x154` varied in all 264 runs.

## What was measured

The short tests used GT7 1.73, Suzuka full course, individual time trial, automated inputs and Type C decoder 0.2.0. The sample covers 20 of 24 planned cars. It includes 67,595 original packets and 66,240 packets between the first and last commanded IDs. Five interrupted attempts were excluded. Nineteen runs passed every check, giving 62,643 driving packets and 193 braking runs of at least 12 consecutive packets. **Tomahawk X is exploratory.** It passed 11 of 12 checks. Its longest qualifying braking stretch after lift-off lasted 11 packets before the time limit.

Read the two profile bytes in decimal order, `0x13E / 0x13F`. Both stayed fixed through each recording. Define **Q** as the four binary32 channels at `0x140, 0x144, 0x148, 0x14C`, **Y** as `0x150` and **S** as `0x154`. Active means at least one numerically nonzero reading in the driving window. The table describes observations for these vehicles only.

| Profile | Cars | Q activity | Y activity |
| --- | --- | --- | --- |
| 9/0 | Škoda VGT, YANGWANG U9, Hyundai N 2025 VGT | All four | None |
| 4/1 | Jaguar VGT Coupé, Jaguar VGT SV | Front signed zeros, rear +0 | Both signs |
| 4/0 | Porsche Mission X | Front signed zeros, rear +0 | None |
| 2/1 | Porsche 918 Spyder, Dodge SRT Tomahawk X VGT | Front pair | Both signs on the 918. Only negative values and zero on the Tomahawk |
| 0/1 | Xiaomi SU7 Ultra, Toyota GR010 Hybrid, Audi R18, Opel Corsa GSE VGT, Honda Fit Hybrid, Porsche Taycan Turbo S | None | Both signs |
| 0/1 | Chevrolet Chaparral 2X VGT | None | +0 throughout |
| 0/0 | Hyundai N 2025 VGT (Gr.1), Honda NSX ’17, HRC NSX Gr.4, Toyota Prius G, Toyota Prius Z Plug-in Hybrid | None | None |

Five cars activated Q and ten activated Y. Two activated both groups within the same run. The older archive contained no simultaneous activity. The Tomahawk alone now supplies a counterexample at packet level. Q was active in all 3,597 samples, including the 1,962 with Y negative. Its pneumatic auxiliary system also makes electrical recovery an unsafe inference from the sign of Y.

Of the eleven cars with `0x13F = 1`, ten showed Y activity. The Chaparral sent 3,297 positive zeros. None of the nine with `0x13F = 0` activated Y. The Hyundai variants differ, as do the Fit, 918 and Prius hybrids. The two Prius models and Chaparral also kept S at zero. These observations prevent a general powertrain classifier based on either byte. Both bytes remain **uncertain**.

### Comparison populations

- Of **6,379,293** Type C packets in the 264 setup runs, 5,784,983 in 238 runs were re-read from verified decoded copies. The five channels contained only positive zeros. The 26 reserved runs stayed closed. Existing summaries supplied their profile, numerical activity and S variation. Their sign counts are blank. Each run contributes one recording.
- A separate 17-recording historical comparison covered 269,991 packets. Two stationary recordings provided no eligible moving pairs. The earlier [23-ID study](powertrain-signals.md) has its own dates and inclusion criteria. These populations overlap.
- The separate Corvette CX.R replay provided a 2/1 comparison. Of 6,914 Type C packets, 4,213 had an active front channel and 4,135 had nonzero Y. Replay build and setup are unknown. It contributes to neither campaign count.

## Code 4 and the sign of zero

[Per-car sign counts](../evidence/zero-signs.csv) · [Code register](../register/codes.csv)

IEEE 754 binary32 represents +0 as `0x00000000` and −0 as `0x80000000`. They compare equal numerically. Read the original little-endian word before decimal conversion. For example, multiplying +0 by a finite negative value can produce −0. A signed value rounded toward zero can also leave a sign bit. The telemetry alone cannot identify the operation.

On the two Jaguars and Mission X all four magnitudes stayed at zero. For each front channel the same-packet rule was

```text
predict −0 if throttle[0x13C] < 51 or brake[0x13D] > 0
predict +0 otherwise
```

| Car | Both signs correct | Opposite front signs | Both wrong |
| --- | ---: | ---: | ---: |
| Jaguar Coupé | 3,288 / 3,297 | 9 | 0 |
| Jaguar SV | 3,280 / 3,297 | 17 | 0 |
| Mission X | 3,296 / 3,297 | 0 | 1 |

In **9,864 of 9,891** packets the rule matched both sides. One shared sign cannot predict the 26 split pairs. The remaining exception retained two negative zeros at throttle 101 and brake 0, one packet after brake 15. Across the three cars both signs were positive in all 1,348 full-throttle samples and negative in all 1,212 braking and 248 coast samples.

On the Jaguars this rule matched the sign of Y in **6,594/6,594**, including 627 negative zeros. Mission X kept Y at +0 even as the front-left sign changed 68 times. This supports a per-channel direction effect. It provides no evidence of a new status flag or a direct motor count. The Audi e-tron VGT remains a community report outside this sample.

## Wheel speed, radii and time alignment

[Axle comparisons at five alignments](../evidence/wheel-ratios.csv)

Use the FL, FR, RL, RR order established on the Škoda. Orient forward rotation by reversing the sign of the four wheel speeds starting at `0x0A4`. At two consecutive packets with both throttle and both brake bytes zero, the three 9/0 cars closely followed

```text
abs(Q_left[t] / Q_right[t]) ≈ abs(ω_left[t−1] / ω_right[t−1])
```

Each test is one axle at one packet. Keep like-signed Q values above 0.001 in magnitude, previous speed above 40 km/h and absolute log wheel-speed ratio above 0.001. Compare the same eligible rows at offsets −2 through +2. The tolerance on the absolute difference of log ratios is 0.000001. The previous packet matched **490/490**, the current packet **1/490**, and the previous packet with sides exchanged **0/490**.

For cross-axle reconstruction let `c` be the front-to-rear ratio of `sum(Q) / sum(ω_previous)` computed separately for each axle. Use the same packet’s rear-right Q as reference.

```text
Q_est[i,t] = Q[RR,t] × ω[i,t−1] / ω[RR,t−1] × (c for front, 1 for rear)
```

- **Škoda** gave `c = 0.08527855` on 52 calibration samples. Using the unrounded estimate, all three remaining channels matched together on 2,687/2,687 samples across 53 stretches in eight eligible older recordings. Current speeds gave zero matches. The ninth recording had no eligible points. This requires all Q below −0.001 and forward speeds above 1 rad/s. Relaxing the magnitude cutoff to 0.0001 gave 2,692/2,697.
- **Hyundai** gave `c ≈ 0.30828681` on 130/130 calibration samples. On the **U9**, c ranged from 0.11073 to 0.73820. A fixed median failed all 74 comparisons, while independent axle coefficients preserved both side ratios in all 74. Each has one run.
- **918** had opposite front signs in 56 of 81 coast samples. In 53 the absolute sum was at most 10⁻⁸. Averaging the pair would discard that activity. On the **Tomahawk**, the two front values matched each other in 78 selected comparisons despite unequal angular speeds.

For each side of the three 9/0 cars, `peak_abs_front ≈ peak_abs_rear × radius_front / radius_rear` within 1.28 × 10⁻⁷ raw units. These are separate observed maxima. Under a common torque scale they would be consistent with equal limiting tangential forces. If Q tracked power, the coast ratios would instead be consistent with equal torque across an axle. A damping law can also generate a speed dependence.

Power requires torque and angular velocity at the same shaft, `P = τω` with `ω = 2π RPM / 60`. At the wheels `P = Σ τᵢωᵢ`, peripheral speed is `r|ω|`, and `τ/r` approximates contact force only when wheel acceleration and losses can be neglected. Slip separates peripheral and vehicle speed. The evidence supplies no general conversion to Nm or kW.

## Counting rules and interpretation

In [cars.csv](../evidence/cars.csv), Q columns count packets with **any** matching component. Y columns separately count both signs of zero and both nonzero signs. S extrema retain the original scale. Presence uses the entire driving window. Phase counts require `(flags & 0x47) == 1` and all four surfaces T or C. Full throttle requires both throttle bytes at 255 and both brakes at zero. Coast uses four zeros. Braking requires both throttles zero and both brakes at least 100. Consecutive IDs define runs. These phase rules differ from the earlier archive.

A one-step alignment is specific to the relation tested. The best alignment between axle speed and engine rpm also varied by model. A subsequent sample can help an offline comparison but is unavailable for live prediction. See [the positive branch of Y](cornering.md), [the changing sign of S](driveline.md) and [why zero throttle is ambiguous](throttle-zero.md).
