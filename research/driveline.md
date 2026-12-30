# What 0x154 follows through shifts, lift-off and braking

[Research index](README.md) · [Experiment glossary](../docs/glossary.md) · [Data](../evidence/README.md) · [Run the checks](../scripts/README.md)

**30 December 2026** · [Timing study](0x154.md) · [Steady full-throttle reference](reference-checks.md#0x154--normalized-driving-torque) · [Indicated zero throttle](throttle-zero.md)

**A candidate equation reconstructs the first sign change within one packet in 2,059 of 2,060 selected transitions.** Its terms connect the engine, driven wheels and, on the Alfa Romeo 4C, the boost signal. The data still admit several physical interpretations of `S = 0x154`.

The [field register](../register/fields.csv) keeps its original calibration scope. The normalized torque curve beat normalized power in 78/78 recordings, covering 243,528 steady full-throttle samples and four combustion-engine configurations. Pooled errors were 2.11 and 7.26 percentage points respectively. Multiplication by the matching setup’s peak torque gives a conditional estimate in Nm there. Keep S signed and unclipped in every phase. The transient results below use raw S units.

## 1. Why the sign can change between sessions

On Giulia GTAm and 911 RSR, 108 pairs of matched braking stretches had opposite signs across the earlier and later recording groups. The groups also differ at [transmission state edges](0x154.md). In a 101-file analysis the term inferred from full throttle reduced the error on rapid braking fluctuations in 87/87 recent files. After correction, the earlier residual still exceeded the later residual in all 38 qualifying matched pairs. In 28 pairs even the signs still differed.

Other vehicles provide two checks on generalization.

- Across ten further models, assuming a negative sign throughout left 191 exceptions in 6,133 braking stretches. Adding engine rpm, its step change and modulated brake input recovered 110 positives and introduced nine false positives, leaving 90 errors. Each recording was excluded in turn. The inputs describe the same interval as S.
- In an independent comparison by vehicle type, 125/146 matched braking **sample pairs** on five electrified models had opposite signs. All 21 Opel pairs stayed positive. Two Škoda samples with nearly identical speed and rpm had the same mean Q of −0.94835335, while S changed from +0.18712 to −0.29667. A positive scale factor alone cannot explain this.

Recording date, setup, track and game build are not fully matched. The observed change around the 1.73 release cannot be assigned uniquely to that update.

## 2. Transmission timing and the 4C exception

Let **L** be the first return of `0x0F8` to 1 after the shift. Flag bit 3 at `0x08E` carries the same observed state. In 2,443 complete 4C and 911 RSR shifts, every S word at L equalled the preceding 32-bit word and every word at L+1 differed. Engine rpm already changed at L in 2,441 cases. No initial falling edge in this selection repeated the previous S word. This isolates a single-channel timing effect.

| Selection | Eligible returns | Exact S repeats at L |
| --- | ---: | ---: |
| 238 setup recordings, 10–28 December | 17,577 | 17,577 |
| Historical Giulia and 911 RSR, 27 November–5 December | 334 | 0 |
| Stable state 1 over three packets in the recent control | 4,586,755 comparisons | 57 |

The 334 historical returns instead followed `S[t] ≈ 0.05333317193 S[t−1] + 0.66833323298 S[t−2]`. These narrower selections overlap the [larger edge study](0x154.md). Their counts must stay separate. A state bit cannot establish clutch travel, slip or mechanical lock by itself.

During 3,947 selected recent downshifts across 11 models, the second packet in state 0 had `abs(S) < 0.00001` while longitudinal acceleration was negative throughout. Both axles slowed in 3,924 cases. The **4C** differed. All 85 eligible second packets had negative S, with median −0.06994. Across 479 selected samples from 123 downshifts, a regression on previous rpm had error 0.000439, versus 0.001441 for current rpm and 0.006465 for `0x13D` alone. A broader check of the **911 RSR** also found 49 positive pulses near the rev limit in 48 extended downshifts.

### What the data can separate

On 133,285 recent braking samples from 12 models, forcing direct multiplication by the gear ratio increased mean error **12.7-fold** when withholding the tested gear and recording. This weakens a simple wheel-torque interpretation. A downstream quantity divided by the ratio could still resemble an engine-side equivalent.

Using brake-free references improved reconstruction on 17,456 high-rpm samples across 117 files. Mean absolute error fell from 0.05300 to 0.00399. The remaining signed bias was negative on all three models. In a wheel balance, transmitted torque, wheel braking torque and tyre force times radius can offset each other while leaving the same angular acceleration. The body acceleration constrains total force, with resistance and grade also entering. These observations cannot uniquely allocate engine resistance, clutch reaction and the two axle brake torques.

## 3. Energy and motion after the shift

[Response scores and event counts](../evidence/shift-response.csv)

Of 1,138 selected upshifts, 1,005 were common changes from 2→3 through 4→5. Let A start the final continuous stretch in the new gear where `0x091 = 0` through L, with `0x13C = 255`. At constant engine inertia Jₑ, the loss from A to L is `Jₑ(ω_A² − ω_L²)/2`. Dividing the final interval’s loss by the whole cut loss cancels Jₑ.

The median share in that **last interval of the cut** was about 79% on the Porsche and 20% on the 4C at Suzuka. The Porsche’s S was still near zero. Extending the endpoint to L+8 changes the denominator. The 79% cannot be used as the fraction delivered to the wheels.

For **947** events the gear stayed constant, state stayed 1, both throttle bytes were 255 and both brakes were zero from L+4 to L+16. The rear wheels lost rotational energy between +4 and +8 while the car gained translational energy. Both gained between +12 and +16.

| Question | Observed result | Remaining limitation |
| --- | --- | --- |
| Can equivalent inertia help? | Fitting on 118,213 stable steps improved acceleration reconstruction in 32/32 excluded recordings. At an assumed 950 kg the 4C estimate referred to the rear axle was 12.83 kg·m², with individual estimates of 12.60–13.15. The RSR gave 0.00892–0.00936 m² per unit mass. | Rotating parts and unmodelled terms are combined. Gear and ballast comparisons on the 997 and M4 did not isolate input and output inertia robustly. |
| Can tyre storage close the balance? | The early residual exceeded the estimated elastic change in 931/947 events. It grew from +4…+8 to +8…+12 in 939/947. At native alignment the tested combination of symmetric front inertia, proportional loss and fixed-shape slip could not cancel the change in 922/947. | Changing the timing assigned to body motion affects the result. A phase, gear and lateral-acceleration correction reduced the 4C early median absolute residual from 318 to 68 J. It identifies no physical energy sink. |
| Is torsional motion visible? | A damped oscillation fit the engine-to-wheel speed gap better than two real decays in 753/799 long events. Apparent 3→4 frequency was about 4.0 Hz on the 4C and 5.4–5.6 Hz on the RSR. | In 228 4C shifts into fourth, the assumed preload gave 56.4 J of net elastic release and 9.4 J dissipated from +4 to +16. Median absolute residual moved from 453.1 to 453.9 J. The torsion model did not close the balance. |

The joule figures depend on mass, inertia, alignment, force calibration and preload. Absolute energy delivered, dissipated or retained by individual parts remains unidentified.

### Does an intermediate inertia improve prediction?

Use the first four intervals after L+4 to initialize motion, then score engine, rear-wheel and body accelerations over L+9…L+16. Scale each channel by its calibration standard deviation. Lower joint error is better. M3 represents three coupled masses, M4 adds an intermediate inertia, and V3 gives a viscoelastic alternative of comparable complexity.

| Series | Upshifts | M3 | M4 | V3 | M4 beats M3 | M4 beats V3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4C Suzuka | 424 | 0.314 | 0.249 | 0.315 | 424 | 424 |
| RSR Suzuka | 317 | 0.265 | 0.227 | 0.268 | 298 | 298 |
| RSR Barcelona | 206 | 0.288 | 0.254 | 0.292 | 183 | 181 |

M4 improved on M3 in **905/947** events and on V3 in **903/947**. A regularized linear model using early motion nevertheless beat M4 in 31/32 files. On the extended tail M4 beat M3 in only 22/32 files and V3 in 18/32. On the 4C a single oscillation plus two decays reproduced the apparent separation of peaks. On the Porsche the fast component helped mainly at L+9 and L+10. The number and location of physical elastic elements remain open.

## 4. A candidate dynamic equation

[Full-load errors](../evidence/full-load.csv) · [Crossing counts](../evidence/crossings.csv) · [Closed-throttle errors](../evidence/closed-throttle.csv)

The comparison uses 777,517 packets in 32 recordings. Twelve automated 4C sessions were at Suzuka. The manually driven 911 RSR contributed ten each at Suzuka and Barcelona. The joint full-load comparison withheld one 4C file and one entire Porsche circuit at a time, giving 24 overlapping calibration splits. Trial design and model selection used this archive. File exclusion limits parameter leakage but cannot provide prospective validation.

```text
S_est = P + C − K a + H (a − b)
a = change in engine rpm over one step
b = change in mean rear wheel speed expressed in engine rpm using a fitted gear factor
B = raw 0x050
```

P is a vehicle-specific net output map. At full load it uses a cubic rpm term, with B, its interaction with rpm and its step change on the 4C. The RSR channel stayed at zero. At closed throttle, C can account for previous speed mismatch, gear and brake terms. P and C are fitted jointly. H here is a driveline coefficient, unrelated to the turning threshold in [cornering.md](cornering.md).

With `C = 0` and `H = K/2` the full-load candidate becomes

```text
S_est = P_car(rpm, B, ΔB) − K (a + b)/2
median fitted K ≈ 0.001433 raw S units per rpm increment at the nominal 60 Hz step
```

The increments are per consecutive packet ID. Replacing them with derivatives per second would require rescaling the coefficient. See [UDP timing](udp-timing.md). K has no established interpretation as a physical moment of inertia.

- In 269 fixed-gear recoveries, starting the comparison at +4, simultaneous engine and rear motion reduced the error on ΔS against zero change by 90.7–91.2% on the Porsche. On the 4C it reduced error by 3.5%, rising to **68.4%** with boost dynamics. Subtracting a fixed multiple of B left an rpm-dependent error.
- After shifts, motion reduced ΔS error relative to a gear-and-step mean by 46.2% on the 4C and 84.7–86.5% on the RSR. These are simultaneous reconstructions. The motion at the target step is already known.
- Against separate full-load coefficients, the symmetric model changed level RMSE by −4.82% on the 4C, +0.95% at Suzuka and +0.51% at Barcelona on the Porsche. Barcelona ΔS RMSE rose by 5.35%. Similar accuracy on levels does not establish a universal law.

### Sign transitions

Select non-overlapping 13-packet windows centered on crossing throttle code 64, reaching at most 25 on one side and at least 110 on the other. Require agreement of the throttle bytes, a constant gear from 2 to 5, stable state, continuous motion on asphalt, at least eight clean steps and ten connected steps. Engine speed must exceed 2,700 rpm on the 4C or 3,800 on the RSR and stay below its reference limit. Bound each increment by 100 rpm per step and the speed mismatch by 125 rpm.

Of **2,066** windows, 2,060 had the expected directional crossing. Fourteen had multiple crossings. Score the first. Refit the output map with rpm, a cubic throttle basis and one step of control history. Use the 4C boost terms when applicable and a single quadratic drag curve at zero throttle. The full-load symmetric row uses the coefficients from the corresponding calibration splits. The displayed median is rounded.

| Method | Exact packet | Within one packet | Spurious crossings in six other windows |
| --- | ---: | ---: | ---: |
| Fitted throttle threshold | 1,008 | 1,973 | 6 |
| Output map alone | 1,775 | 2,051 | 6 |
| Full-load symmetric coefficients | 2,016 | 2,059 | 0 |
| Refit symmetric coefficient | 2,018 | 2,059 | 0 |
| Separate coefficients at zero and positive throttle | 2,020 | 2,059 | 0 |
| Further split by estimated production sign | 2,016 | 2,059 | 0 |

The full-load symmetric version was 21 early, 22 late and missed one brief reversal. In third gear on the 4C, S dipped to about −0.00021 for one packet then reached +0.00023. The reconstruction stayed just positive.

### Braking, coast and the limits of K

For closed-throttle analysis require gears 2–6, speed above 60 km/h, stable state, slip below 12%, both increments below 70 rpm in magnitude and mismatch below 100 rpm. For at least six steps both throttles must be zero and both brakes must either stay zero or both stay positive. Of 70,768 points, 3,563 were coasting and 67,205 braking.

In braking **98 of 67,205** S values were positive across 44 stretches in 14 files. The 4C accounted for 93. In all 98, both a and b were negative and the estimated P + C was negative. The positive term −Ka can outweigh resistance during rapid deceleration. This provides a possible explanation for a positive reading with throttle indicated closed.

| Constraint with an extended map | Packet-weighted MAE on 67,107 negative braking points |
| --- | ---: |
| Keep full-load K and H | 0.001035 |
| Keep full-load K, refit H | 0.000874 |
| Refit K and H per car, share across three phases | 0.000873 |
| Separate K and H by phase | 0.000865 |

The extended map adds prior speed mismatch and gear. Braking adds both brake inputs, squared terms, rpm interactions and changes. The shared fit gives full load, coast and braking equal weight in calibration. The table weights evaluation by the number of negative packets. The separate fit recovered 91 of 98 positives with two false positives. At 146 isolated brake transitions, the fixed full-load coefficients with the fitted map left a median absolute jump residual of 0.00085.

The extra improvement from phase-specific coefficients is under 1% relative to the refitted shared model. Only 295 coast points, including 13 on the 4C, could be matched to full load on motion. The comparison cannot decide whether physical inertia changes. The [controller-log analysis](throttle-zero.md) also shows why the zero-throttle group is heterogeneous. No result here identifies S uniquely at the crankshaft, clutch or driven wheels.
