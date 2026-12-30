# Research by question

[Packet guide](../docs/README.md) · [Glossary](../docs/glossary.md) · [Data](../evidence/README.md) · [Reproduce a result](../scripts/README.md)

Choose the question that matches your measurement. Each article gives its own vehicle selection, comparisons and limitations.

## Packet timing and reference checks

| Question | Study | Data |
| --- | --- | --- |
| How do packet arrival and lap time differ? | [UDP timing](udp-timing.md) | [Rates per recording](../evidence/udp-rates.csv) |
| How were steering, gears and full-load torque checked? | [Reference experiments](reference-checks.md) | [Steering samples](../evidence/rsr-0x168.csv) |

## Powertrain signals

| Question | Study | Data |
| --- | --- | --- |
| Which profiles appeared before the targeted runs? | [Earlier archive of 23 vehicle IDs](powertrain-signals.md) | [Counts per phase](../evidence/powertrain-counts.csv) |
| Which cars activate the five channels? Why do zeros have different signs? | [20 cars, 264 setup runs and wheel kinematics](powertrain-20.md) | [Vehicle profiles](../evidence/cars.csv) |
| Why can `0x150` reach zero at full throttle? | [GR010 and R18 turn model](cornering.md) | [11 episodes](../evidence/corner-full-episodes.csv) |

## Torque and transmission

| Question | Study | Data |
| --- | --- | --- |
| When does `0x154` repeat an earlier value? | [Timing across recording periods](0x154.md) | [Counts by car](../evidence/0x154-by-car.csv) |
| What explains sign changes and the energy lost in a shift? | [Driveline, inertia, boost and braking](driveline.md) | [Sign changes](../evidence/crossings.csv) |
| Can a positive command look like zero throttle? | [4C trigger logs and 911 RSR comparison](throttle-zero.md) | [Commands](../evidence/trigger.csv) |

For a torque interpretation, start with the [four steady full-throttle configurations](reference-checks.md#0x154--normalized-driving-torque). The dynamic studies test candidate equations beyond that calibration. The [open questions](../README.md#help-us-validate-the-protocol) describe what would distinguish the remaining explanations.
