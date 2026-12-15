# Proposal

## Why

The car now has four motors on two drivers (left side, right side) but the software drives one motor over SSH. A terminal cannot report key release or two keys held at once, so WASD steering (W+A, S+D, ...) is impossible over SSH. The team wants to drive the car with WASD.

## What Changes

- Drive the car as two sides (left, right) using differential steering: forward/backward keys for throttle, left/right keys for steering, a steering key alone pivots in place (default keys W/S/A/D).
- Read the keyboard as a set of currently held keys with real key-up, so combinations work and release stops the car at once.
- **BREAKING**: remove SSH terminal driving. The "SSH drops" and "0.6 s key-repeat timeout" behaviour is replaced by stop-on-release and stop-on-focus-loss.
- Reverse steering follows a car-like convention: backward+left swings the rear to the left, backward+right to the right.
- Add an emergency-stop key (default Space), a brake of at least 0.1 s before a side reverses direction (driver constraint), and a 0.5 s loop watchdog.
- Make the keys (defaults W/A/S/D, Space, Q), speed, ramp time, steering strength, brake time, watchdog time, PWM frequency and per-side motor inversion configurable in one place. GPIO pins live in their own file (`parts/motor/pins.py`), with placeholders until the car is wired. Default max speed drops from 80 % to 40 %.
- Out of scope: encoders and PID, autonomous driving, camera, any remote/web client.

## Capabilities

### New Capabilities
<!-- none: the drive behaviour stays in motor-drive -->

### Modified Capabilities
- `motor-drive`: from one motor driven over SSH to a two-sided WASD skid-steer drive with mixing, per-side ramp, brake-before-reverse, emergency stop, configurable parameters and stop-on-focus-loss.

## Impact

- Code: `logic/drive.py` (loop, mixing, ramp, watchdog; terminal/SSH reading removed), `parts/motor/actuator.py` (two sides, inversion), new `parts/motor/pins.py`, new config module, tests under `tests/`.
- Dependency: adds `pygame-ce` (pygame) for keyboard input (design.md). Needs a desktop session on the Pi (keyboard attached or remote desktop).
- Docs: `CLAUDE.md` project section and motor-drive rules, `openspec/specs/motor-drive/spec.md` Purpose.
