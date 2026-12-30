# Why 0x150 can reach zero at full throttle

[Research index](README.md) · [Experiment glossary](../docs/glossary.md) · [Data](../evidence/README.md) · [Run the checks](../scripts/README.md)

**30 December 2026** · [Vehicle profiles](powertrain-20.md) · [Run totals](../evidence/corner-runs.csv) · [11 full-throttle episodes](../evidence/corner-full-episodes.csv) · [Numerical examples](../evidence/corner-examples.csv)

**A speed envelope and a turn-dependent attenuation account for all 24 exceptional full-throttle samples in the Toyota GR010 and Audi R18.** The 24 belong to 11 episodes. Widening the input criterion gives 65 zeros in 22 episodes. They all came from two historical recordings. This is a retrospective model of the positive branch of `Y = 0x150`.

## 1. Speed and throttle

Use consecutive clean packet IDs in the [driving sample](powertrain-20.md#counting-rules-and-interpretation). Of 37,858 pairs across five recordings, 16,584 had Y above zero. Every positive reading had both current brake bytes zero, upstream throttle `g = 0x13C` at least 51 and previous longitudinal speed inside the model-specific window.

Define `clip(x) = max(0, min(1, x))`. The longitudinal speed `v` is **3.6 times the previous packet’s `0x04C`**, in km/h.

```text
L = M × clip(min((v − T)/(160 − T), (240 − v)/40))
observed upper bound on Y = L × clip((g − 50)/204)
```

| Model | Car ID | T (km/h) | M (raw) | H (m/s²) |
| --- | ---: | ---: | ---: | ---: |
| Toyota GR010 Hybrid ’21 | 3499 | 120 | 0.400270536 | 13.87637101218419 |
| Audi R18 ’16 | 3334 | 80 | 0.250169085 | 14.77714111805549 |

L rises to the plateau at 160 km/h, stays there through 200 and reaches zero at 240. The high-speed observations come from older recordings. M fits an empirical factor of 1.00067634 times 0.40 or 0.25. It has no established power unit.

With tolerance 10⁻⁶ the speed-only envelope had zero exceedances at `t−1` and 2,500 at `t`. The one-count throttle margin matters. Replacing 50 by 51 produced 2,795 exceedances. With brakes released and speed in range, zero of 53 samples at g = 50 and all 43 at g = 51 were positive. These observations bound an output. They cannot establish an internal quantizer.

## 2. Turning

The heading rate of the car body can differ from the turning rate of its path. To reproduce the body measure, rotate world up `(0,1,0)` into vehicle coordinates using the inverse of the XYZW quaternion at `0x01C–0x028`. Call the result n. With local angular velocities `ωx, ωy` at `0x02C, 0x030` and world velocity vector V at `0x010–0x018`, compute

```text
Ω = (nx × ωx + ny × ωy) / (nx² + ny²)
D = norm(V) × abs(Ω)
R[t] = D[t−1] / (H × (1 − 0.0125 × number_of_C_surfaces[t−2]))
F[t] = clip(2 − R[t])
estimated Y at full throttle = L × F[t]
```

Use rad/s for Ω and m/s for the magnitude of the 3D velocity. Count ASCII `C` in `0x158–0x15B` two packets back. The two speed measures serve different roles. Reject a degenerate horizontal projection or missing history. Avoid rounding R near 2.

F is one through R = 1, one half at R = 1.5 and zero from R = 2. A return below 2 restores positive capacity. Actual output still depends on speed, controls and branch. A single threshold on D alone fails even on four T surfaces. The Toyota had zero at D = 27.9729 with S still +1.11503. The Audi retained Y ≈ 0.000729 at D = 29.5111.

### Calibration

Only the two Suzuka runs labelled `cal` supplied H. Use the median of `D[t−1] / (2 − Y/L)` with two consecutive full-throttle packets, three valid moving packets, TTTT at `t−2`, v above 100 km/h, L above 0.01 and `0.0001 < Y/L < 0.9999`. This excludes every zero. Leaving out one calibration stretch at a time gave 13.876362–13.876382 and 14.777138–14.777146. Twelve calibration points with C surfaces support the approximate 1.25% reduction in H per C wheel. The surface estimate has little independent support.

## 3. Counts, errors and counterexamples

The primary zero test requires two clean packets with consecutive IDs, `T < v < 240`, current `g ≥ 51` and both brakes zero. For the full-throttle subset require both throttle bytes 255 and both brakes zero at t and t−1. Use exact numeric zero. Neither sign of zero counts as activity.

| Recording | Eligible | Zeros | Episodes | Full-throttle zeros | False positives | Misses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GR010 calibration | 1,532 | 0 | 0 | 0 | 0 | 0 |
| R18 calibration | 1,887 | 0 | 0 | 0 | 0 | 0 |
| GR010 comparison 1 | 716 | 0 | 0 | 0 | 0 | 0 |
| GR010 comparison 2 | 6,680 | 28 | 8 | 2 | 0 | 0 |
| R18 comparison | 5,984 | 37 | 14 | 22 | 0 | 0 |
| **Total** | **16,799** | **65** | **22** | **24** | **0** | **0** |

- All 65 were +0. Neither flag bit 10 nor bit 11 was set at any of them. The 16,734 nonzero readings include 150 negatives. Four zeros had a C surface two packets earlier.
- The largest R with nonzero Y was **1.999898** at Y ≈ 0.000038745. The smallest R at zero was **2.007058**. Continuing the observed ramp gives the candidate boundary 2. No sample pins down the exact threshold inside that gap.
- Requiring three clean packets, two consecutive moving intervals, the same lap, changed position, increasing receive times and gaps at most 250 ms retains 16,791 samples and 64 zeros. The one excluded R18 zero had surface codes TTTG at t−2, then TTTT twice. The primary screen requires T or C at t−1 and t.
- For 10,300 full-throttle points above 100 km/h with three clean, time-contiguous packets, maximum absolute raw error was below 1.50 × 10⁻⁵. Low-speed Audi errors reached 0.00331. For 4,879 comparable partial-throttle points with matching throttle bytes, multiplying LF by the band from `clip((g−51)/204)` to `clip((g−50)/204)` left eight exceptions at tolerance 0.00002.
- Under other inputs 16 Toyota readings remained negative beyond the turn threshold. Applying this model as a universal zero mask would destroy data.

The hypothesis was developed with access to the comparison data. The absence of classification errors describes this selection only. An independent test would fix H, the surface factor and both lags before collecting a new run.

## Recheck the calculation

[check_research.py](../scripts/check_research.py) recalculates R and the zero classification from the public examples. The 77 rows include every selected zero and 12 nonzero comparisons. The selection includes points near the boundary and two other comparisons. It is intentionally enriched for zeros. Use [corner-runs.csv](../evidence/corner-runs.csv) for the full denominators. In [corner-full-episodes.csv](../evidence/corner-full-episodes.csv) R can already exceed 2 before the full-throttle selection starts. A full-throttle episode can be part of a longer zero episode.

The [decoded CSV check](../evidence/README.md) requires actual history across three consecutive packet IDs. It reports the primary and strict counts separately. On the original windows it returned 16,799 eligible points, 65 zeros, 24 full-throttle zeros and 64 strict zeros. It never replaces a measured value or fills a gap.
