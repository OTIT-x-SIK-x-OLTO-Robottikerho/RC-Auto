# Design

## Context

- Four FIT0186 motors on two DRI0041 drivers: driver A = left side, driver B = right side. Same-side motors share one PWM pin and one IN1/IN2 pair, so the code sees two sides.
- Today `parts/motor/actuator.py` builds one gpiozero `Motor` and `logic/drive.py` reads a terminal over SSH (see `specs/motor-drive/spec.md` for the new requirements).
- A terminal cannot report key-up or two keys at once; that is why SSH driving is dropped.

## Goals / Non-Goals

**Goals:**
- Smallest code that meets the spec, testable without hardware or a display.
- All tunable values in one config module.

**Non-Goals:**
- Encoders, PID, autonomous driving, camera.
- SSH or any other remote input.
- Reading the config from a file or CLI flags (a Python module is enough for v1).

## Decisions

### Pygame for keyboard input
Installed as `pygame-ce` (same `import pygame`; plain pygame has no Python 3.14 wheel, so it would build from source on the Pi). `pygame.key.get_pressed()` gives the held-key set with real key-up. A small window must exist and have focus. `WINDOWFOCUSLOST` and `QUIT` events map to "clear all keys" and "exit".
- Alternative: `evdev` reads `/dev/input` directly. No window and no focus issue, but needs the `input` group and a keyboard on the Pi (no remote desktop). Rejected: pygame also works through a remote desktop.
- The loop takes a `read_keys() -> set[str]` function, so tests pass a fake and never open a window.

### Settings in one module
`logic/config.py` holds the settings as typed module variables (the defaults the operator may edit): `max_speed = 0.4`, `ramp_time = 1.0`, `steer_gain = 0.5`, `brake_time = 0.15`, `watchdog_time = 0.5`, `pwm_frequency = 1000`, a `keys` map (forward `W`, backward `S`, left `A`, right `D`, emergency stop `Space`, quit `Q`), and per side the `inverted` flag. The loop reads keys by role, never by letter. A `check_config()` raises `ValueError` naming the bad value (max speed outside 0..1, ramp time <= 0, brake time < 0.1, watchdog time <= 0, one key used for two roles). It runs at start. Rule of thumb: a value someone may need to tune is a setting, not a literal in the logic.
- Alternative: YAML/JSON file. Rejected: a parser and a file for a dozen values.

### Pins in one file
GPIO (BCM) numbers for both sides (PWM, IN1, IN2) live only in `parts/motor/pins.py`, not in the config or the logic. The wiring is not done yet, so the file starts with placeholder numbers marked `TODO: confirm wiring`; the bench test checks them before power-on. `CLAUDE.md` is updated from "pins only in `actuator.py`" to "pins only in `pins.py`".

### Pure mixing function
`mix(held, steer_gain) -> (left, right)` in `logic/drive.py`:
```
if forward and backward: return (0, 0)   (stop, whatever the steer keys do)
throttle = forward - backward      steer = right - left   (held keys, by role)
steer_for_mix = steer * sign(throttle) if throttle != 0 else steer
left  = throttle + steer_gain * steer_for_mix
right = throttle - steer_gain * steer_for_mix
scale = max(1, abs(left), abs(right))     -> left/scale, right/scale
```
Checked by hand: `S+A` gives left -0.5, right -1.5 (right faster backward, nose right, rear swings left, as the spec says). `A` alone gives -0.5 / +0.5, a pivot at half of max speed with the default gain.

### Per-side ramp and brake state
Each side has a small state: current speed, `last_direction` (the last non-zero spin direction, kept after the side stops) and `stopped_at` (the last moment it spun in that direction). Each loop tick: target = mix value * `max_speed`. If the sign of the target is the opposite of `last_direction`, the side stays at 0 until `now - stopped_at >= brake_time`; this also covers a quick release-and-reverse. Otherwise speed rises at most `max_speed / ramp_time` per second (fixed slope, so a lower target is reached sooner) and drops at once. A class `Side` fits (state that belongs together and a fake for tests).
- gpiozero `Motor.stop()` sets IN1 = IN2 = 0, which is the driver's brake state (assumed from the DRI0041 table, verify on the bench).
- `Motor.value` takes -1..1; the inverted flag swaps forward/backward pins when the motor is built, so the logic never sees it.

### Stop paths
Unchanged shape from the archived design: `try/finally` closes both motors; `Q`, `QUIT`, Ctrl+C, SIGTERM and errors end up there. SIGHUP handling is dropped with SSH. `Space` sets an `estop` flag that clears only when the held set is empty; the quit key is checked before the latch, so `Q` still exits during an emergency stop. A focus-loss event clears the held set (and so also stops the car).

### Watchdog
A frozen loop cannot stop itself, so a small background thread checks the time of the last loop tick and stops both sides if it is older than `watchdog_time`. The check is a plain function `watchdog_expired(last_tick, now, watchdog_time) -> bool`, tested with a fake clock; the thread just calls it every ~50 ms.

### Testing
Tests first, one per scenario. The loop gets a fake key source and clock; gpiozero mock pins as before. `mix` is tested with a table of key combos. Pygame is not imported by the tests (the input function is injected), so CI needs no display.

## Risks / Trade-offs

- Focus lost without an event (window hidden) -> car keeps its last held keys. Mitigation: bench test, and the loop also stops if `pygame.key.get_focused()` is false.
- Pygame needs a desktop session on the Pi -> document it in the README; the bench test checks it.
- Pivot at half speed (gain 0.5) may feel slow, and ±20 % PWM may not overcome stiction with four wheels scrubbing -> tune `steer_gain` and `max_speed`, no code change; if that is not enough, add a minimum-power setting.
- A keyboard unplugged without a key-up leaves the last held keys active; the watchdog does not catch it because the loop still ticks. Mitigation: `Space`/focus loss, and the bench test.
- Brake behaviour of the driver is assumed -> verify in the bench test before the floor test.
