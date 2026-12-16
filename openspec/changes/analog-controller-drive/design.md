# Design

## Context

Today `controller.py` turns the stick into key names, `drive.mix()` turns key names into side values, and `Side.update()` takes -1..1 and ramps it. Only the first two steps are on/off. See proposal.md for why.

## Goals / Non-Goals

**Goals:** analog stick, R2 gate, L2 slowdown, keyboard unchanged.

**Non-Goals:** analog R2 gas, a reverse button, a new controller library, changes to `Side` or the motor code.

## Decisions

- **Pass numbers, not key names.** `read_inputs()` returns a small `DriveInput` (throttle, steer, brake, plus the held stop/quit keys). The keyboard gives -1/0/1, the controller gives analog values, and they are added and limited to -1..1. Alternative: keep key names and add a separate analog channel; rejected because it keeps two paths to mix.
- **`mix()` takes `throttle`, `steer`, `brake`.** Same formula as now (`throttle +/- steer_gain * steer`, steer flipped when reversing, scale down if above 1), then multiply by `1 - brake`. Forward + backward keys together still give zero.
- **Stick shaping:** `value = sign * ((abs - deadzone) / (1 - deadzone)) ** curve_exponent`, with the exponent 2 by default. Settings: `controller_deadzone`, `controller_curve_exponent`.
- **Gate and brake in the controller module.** If R2 is not pressed past a small threshold, the controller returns throttle 0 and steer 0. L2 gives `brake` 0..1. Trigger axes rest at -1 on many pads, so each trigger has a rest value setting and is rescaled to 0..1.
- **Re-arm** uses the same "all released" check, now meaning stick in deadzone and R2 up.

## Risks / Trade-offs

- [Triggers are buttons on some pads (F310, F710 in D mode)] -> allow the trigger setting to be a button as well as an axis (R2 button = fully pressed, L2 button = full brake), and note it in the README.
- [Trigger rest value unknown until tried] -> defaults set from a Logitech X-mode pad; check with `jstest` on the bench.
- [Pivot with R2 held and stick sideways only] -> stays allowed, as the keyboard's steer key alone pivots.
- [`controller_threshold` removed] -> `check_config` and tests change with it.
