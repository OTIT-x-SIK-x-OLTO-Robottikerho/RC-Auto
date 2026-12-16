# Design

## Context

Today `controller.py` turns the stick into key names, `drive.mix()` turns key names into side values, and `Side.update()` takes -1..1 and ramps it. Only the first two steps are on/off. See proposal.md for why.

## Goals / Non-Goals

**Goals:** analog R2 gas, L2 brake/reverse, analog stick steering, keyboard unchanged, an emergency stop when the controller is lost while driving, and a layout the operator can change in `config.py`.

**Non-Goals:** triggers as buttons, a separate reverse button, a new controller library, changes to `Side` or the motor code.

## Decisions

- **Pass numbers, not key names.** `read_inputs()` returns a small `DriveInput` (throttle, steer, estop, quit, active). The keyboard gives -1/0/1, the controller gives analog values, and they are added and limited to -1..1. Alternative: keep key names and add a separate analog channel; rejected because it keeps two paths to mix.
- **Throttle = R2 - L2.** Each trigger is rescaled to 0..1. R2 alone drives forward, L2 alone drives backward, both together cancel (L2 fully pressed with R2 fully pressed = stop). This gives "L2 slows down" while driving forward and "L2 reverses" from a standstill with no extra state. `Side` already brakes for at least 0.1 s before reversing, so L2 from full speed forward brakes first, then reverses.
- **Steer = the stick's left/right axis only.** Up/down is ignored. Shaped by `value = sign * ((abs - deadzone) / (1 - deadzone)) ** curve_exponent`, exponent 2 by default. Settings: `controller_deadzone`, `controller_curve_exponent`.
- **Dead-man switch in the controller module.** If neither trigger is pressed past a small threshold, the controller returns throttle 0 and steer 0, so the stick alone never pivots the car. `mix()` is unchanged.
- **Configurable layout.** Gas and brake are each an `AnalogInput(axis, rest, full)` in `config.py`; a press is `(value - rest) / (full - rest)` limited to 0..1, and a press of `controller_pedal_threshold` or less counts as 0. A trigger (rest -1, full 1) and a stick pushed one way (rest 0, full -1 or 1) are handled by the same code. The steer axis is a plain number.
- **Controller lost while driving.** `Controller` remembers if a pedal was pressed on the last tick. If the controller disappears then, the next `read()` returns one `DriveInput` with `estop` set, and the loop's existing emergency-stop latch does the rest. Lost while idle: only the inputs are cancelled, so a held key keeps driving.
- **Re-arm** uses the same "all released" check, now meaning stick in deadzone and both triggers up.

## Risks / Trade-offs

- [Pedal axis numbers and rest values unknown until tried] -> defaults set from a Logitech X-mode pad; check with `jstest` on the bench. A pad that rests at 0 on a trigger reads as half pressed, so the car would creep: bench test first.
- [Triggers are buttons on some pads (F310, F710 in D mode)] -> not supported; the README says "axes only". A button could be added later as another input type.
- [Pivot with the stick sideways and R2 held] -> allowed, as the keyboard's steer key alone pivots.
- [`controller_threshold` removed] -> `check_config` and tests change with it.
