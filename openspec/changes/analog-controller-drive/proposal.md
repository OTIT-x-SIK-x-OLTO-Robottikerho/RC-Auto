# Proposal

## Why

The controller works like a keyboard: the stick past a threshold is "key held", so steering is on/off and the car cannot be turned a little. There is also no dead-man switch, so a stick left pushed keeps the car driving.

## What Changes

- Racing-game layout: **R2 is the gas** (analog, pressed further = faster) and **L2 slows down and reverses** (pressed further = harder). The **left stick only steers** (left/right, analog).
- Neither trigger pressed: the car stops (dead-man switch).
- If the controller is lost while R2 or L2 is pressed, the car makes an emergency stop.
- The layout is configurable in `config.py` (which axis is gas, brake and steer); the layout above is the default.
- The keyboard keeps working as now (full on/off values), and both inputs can be used together.
- **BREAKING**: the stick threshold setting (`controller_threshold`) is replaced by a deadzone and a curve setting. The stick throttle axis settings are removed (the stick no longer gives throttle).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `controller-drive`: R2/L2 become the throttle, the stick only steers, the mapping settings change, reconnect re-arm needs both triggers released.

## Impact

- `logic/controller.py` (returns numbers instead of key names), `logic/drive.py` (`mix()` and `read_inputs()` take numbers), `logic/config.py` (new settings, `check_config`), `logic/keyboard.py` unchanged in behaviour.
- `logic/side.py` and the motor code stay as they are: `Side.update()` already takes -1..1 and brakes before reversing.
- Tests for controller, mix, drive loop and config; `README.md` and `logic/README.md` settings and mapping notes.
