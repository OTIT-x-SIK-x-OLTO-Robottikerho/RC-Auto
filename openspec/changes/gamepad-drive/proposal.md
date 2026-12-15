# Proposal

## Why

The team wants to drive the car with a game controller as well as the keyboard. A controller can drop out (wireless out of range, battery, cable pulled) and the last stick or button state may stay "held", so the car would keep driving. The program must notice this on every loop tick, stop, and say so.

## What Changes

- Read a game controller through pygame (already used for the keyboard window, see `wasd-skid-steer-drive`) and map it onto the same roles as the keys: forward, backward, left, right, emergency stop, quit. Mixing, ramp, brake and emergency stop stay as they are.
- Keyboard and controller both work; a role counts as held if either source holds it.
- Every loop tick checks that the controller is still connected. On disconnect all controller inputs are cancelled (the car stops unless the keyboard is driving it) and a message is printed once.
- After a reconnect, the controller drives again only once all its inputs are released (no jump start from a stuck stick).
- Controller mapping (axes, buttons, stick threshold) is configurable in `logic/config.py`.
- Out of scope: analog (proportional) throttle and steering, rumble, several controllers at once.

## Capabilities

### New Capabilities
- `controller-drive`: drive the car's roles from a game controller, with a per-tick connection check that cancels inputs and reports a message on disconnect.

### Modified Capabilities
<!-- none: motor-drive behaviour (mix, ramp, brake, stop) is reused unchanged -->

## Impact

- Depends on `wasd-skid-steer-drive` (roles, `mix`, `Side`, loop, pygame window). Apply after it.
- Code: new controller input module in `logic/`, small change in the `logic/drive.py` main/loop to merge the two held sets, new settings in `logic/config.py`, tests under `tests/`.
- No new dependency (pygame-ce is already added).
- Docs: `README.md` and `logic/README.md` drive sections.
