# Proposal

## Why

The controller works like a keyboard: the stick past a threshold is "key held", so steering is on/off and the car cannot be turned a little. There is also no dead-man switch, so a stick left pushed keeps the car driving.

## What Changes

- The left stick drives analog: up/down is throttle, left/right is steer. A small push turns a little, a full push turns hard (deadzone, then a curve).
- R2 must be held to drive. Released, the car stops.
- L2 slows the car down; fully pressed, it stops.
- The keyboard keeps working as now (full on/off values), and both inputs can be used together.
- **BREAKING**: the stick threshold setting (`controller_threshold`) is replaced by a deadzone and a curve setting.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `controller-drive`: stick roles become analog, R2 gate and L2 slowdown are added, the mapping settings change, reconnect re-arm also needs R2 released.

## Impact

- `logic/controller.py` (returns numbers instead of key names), `logic/drive.py` (`mix()` and `read_inputs()` take numbers), `logic/config.py` (new settings, `check_config`), `logic/keyboard.py` unchanged in behaviour.
- `logic/side.py` and the motor code stay as they are: `Side.update()` already takes -1..1.
- Tests for controller, mix, drive loop and config; README settings table.
