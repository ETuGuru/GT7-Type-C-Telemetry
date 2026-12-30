# A zero throttle byte can hide a positive command

[Research index](README.md) · [Experiment glossary](../docs/glossary.md) · [Data](../evidence/README.md) · [Run the checks](../scripts/README.md)

**30 December 2026** · [Sign-transition model](driveline.md) · [Command conversion](../evidence/trigger.csv) · [Detection counts](../evidence/trigger-detection.csv) · [Coast search](../evidence/coast.csv)

**On the Alfa Romeo 4C, the two throttle bytes stayed at zero in all 81 selected samples with stable positive R2 codes 1–3.** This is enough to explain why an 8-bit input can give two responses at the same indicated throttle. The test did not determine the internal precision used by GT7.

## What the two levels mean

Let S denote `0x154`, B the raw boost signal `0x050`, and U the value of `0x091` and `0x13C` when they agree. A diagnostic residual is S minus the fitted lower resistance curve, accounting for rpm and the two motion increments in the [driveline equation](driveline.md#4-a-candidate-dynamic-equation). The **upper group** has a larger residual. S can still be negative.

The lower curve uses a quadratic rpm term and two motion terms fitted in the braking calibration data. Repeat the fit five times retaining absolute residuals at most 0.010. Half the median residual at U = 1 gives the diagnostic separation threshold. This procedure uses S to define the target. Tests of that target use other observations.

| At U = 0 for at least six steps | Samples | Upper group | Contiguous upper episodes | Command log |
| --- | ---: | ---: | ---: | --- |
| 4C, Suzuka | 43,934 | 74 | 33 | Available |
| 911 RSR, Suzuka and Barcelona | 26,834 | 781 | 306 | Unavailable |
| **Total** | **70,768** | **855** | **339** | |

The [closed-throttle sample](../evidence/closed-throttle.csv) includes braking and lift-off. Each model row evaluates the same observations. Filter to one model before adding counts.

## 4C command reconstruction

The controller clamped the requested input x to [0,1], sent `r = round(255 × x)` to the analog trigger and set the digital R2 button whenever r was positive. The command log records x and the ID of the last telemetry packet seen by the controller. Matching program fingerprints and **341,819** unique links across twelve sessions support reconstruction of the submitted command. These IDs give no console acknowledgement of application time.

For small visible movements, correlation was highest at a delay of one step in every eleven-file calibration set. Require `r[t−1] = r[t−2]` to study stable codes. For each excluded file, estimate the typical transmitted U at each code from the other eleven. Require ten stable connected steps, gears 2–6, rpm between 3,100 and 6,600, matched throttle bytes, both speed increments below 70 rpm per step in magnitude and speed mismatch below 100 rpm.

| Stable submitted r | Most frequent U | Matches / selected |
| --- | ---: | ---: |
| 1–3 | 0 | 81 / 81 |
| 4–6 | 1 | 123 / 124 |
| 7–8 | 2 | 94 / 94 |
| 9–11 | 3 | 81 / 81 |
| 12–14 | 4 | 58 / 58 |
| 15–18 | 5 | 69 / 69 |

The only discrepancy among 507 observations was U = 84 at r = 6. The 81 samples at codes 1–3 consist of 34, 28 and 19 observations respectively. **The 81 are a conversion sample. The 74 are an upper-residual sample.** They overlap in 43 points. Each row of [trigger.csv](../evidence/trigger.csv) gives one input code, the number of contributing files and the overlap with the closed-throttle selection.

### Detecting the upper response

Predict an upper response if `1 ≤ r[t−1] ≤ 3`. This rule uses neither S nor B.

| Selection | True positives | False alarms | Misses | True negatives |
| --- | ---: | ---: | ---: | ---: |
| Twelve files, all 43,934 eligible | 73 | 7 | 1 | 43,853 |
| Same submitted code at both preceding steps | 43 | 0 | 0 | 43,726 |
| Separate interrupted attempt | 15 | 0 | 1 | 3,027 |
| Stable subset of that attempt | 8 | 0 | 0 | 3,011 |

All eight errors in the main group occur at command boundaries. A two-step alignment can explain those instances, but selecting the delay after seeing each result would bias the score. The interrupted attempt used the same control policy and was excluded from the main counts due to reception continuity.

Three other observations constrain the interpretation.

1. With U still zero, the median residual step was +0.026506 across 115 activations, −0.026468 across 107 releases and −0.000197 across 45 changes between small positive codes. None of those 45 changes exceeded 0.015 in magnitude. This comparison relaxes the six-step brake stability requirement.
2. On the 4C, predicting ordinary ΔB from previous rpm, B and ΔB and testing the remaining error recovered 74/74 upper points without a false alarm. The threshold used calibration examples at U = 1. This is a second channel on the same recordings.
3. Given that r is already known to be 1–3, the contrast `2B[t] − B[t−1]` distinguished the exact code in 60/81 samples. Using S gave 29/81. Always picking the training majority gave 26/81. On the interrupted attempt the B contrast gave 21/24 versus 10/24 for the majority.

The analog trigger and digital R2 button were always coupled. A threshold, an internal operating state or a steep low-input response could all reproduce part of this behaviour. **R2 is a controller input. The packet flag map gains no new bit.**

## 911 RSR evidence is indirect

The RSR has no synchronized trigger log and B remained zero. In 275 of 306 upper episodes a visible throttle opening followed on the next step, reaching exactly U = 1 in 243. For qualifying transitions to U = 1, the median additional residual was +0.00094 from the upper group and +0.04709 from the lower one. Thirteen episodes had both throttle bytes at zero for six steps on both sides. Their inputs are unknown.

A six-packet motion classifier identified 398 of 781 upper samples, with 76 false alarms and 383 misses. The 4C command explanation remains a hypothesis on the Porsche. Treating its missing controller log as zero would invalidate the comparison.

## Straight-line lift-off

In the original 32 files only **14 of 3,563** brake-free samples passed `abs(lateral acceleration) < 3 m/s²`. All 14 failed the second screen. Three-dimensional speed times absolute body heading rate ranged from 5.84 to 15.85 m/s². The [heading-rate measure](cornering.md#2-turning) is a conservative check on turning and can differ from path curvature under sideslip.

A broader search covered **254 recordings and 5,927,375 packets**. It used the 238 open setup runs, 14 earlier recordings and two additional files. The 26 reserved runs stayed closed. Five recordings lacked a usable driveline reference above 90 km/h. Require motion above 60 km/h, at least 15 stable connected steps, constant gear, asphalt, slip below 12%, rpm mismatch below both 3% and 100 rpm, and increments below 70 rpm per step in magnitude. Both throttle and brake pairs must be zero for at least six steps to count a point.

| Successive screen | Retained |
| --- | ---: |
| Eligible lift-off | 22,824 points |
| Absolute lateral acceleration below 3 m/s² | 828 points |
| Also speed × absolute heading rate below 3 m/s² | 608 points |
| In stretches of at least 12 consecutive steps | 481 eligible points in 34 stretches |
| At least 30 consecutive steps | 0 stretches |

The Honda Integra contributed 416 eligible points in 30 stretches with zero input confirmed by the log. Four historical Giulia stretches contributed 65 telemetry-only points. The wider population differs from the original 32 files. In these brief stretches rpm changed by only about 3–6 rpm per step in magnitude. A slope in the assumed resistance curve materially changes the fitted K. The available straight-line data cannot establish K as a universal physical constant.

**Decoder guidance.** Keep both throttle and brake bytes, preserve the signed S value, and distinguish indicated zero, confirmed zero input and unavailable input. For training or comparison, store the alignment and selection rule with the event. An observed zero on either throttle channel alone cannot label pure lift-off.
