# CLAUDE.md

Guidance for Claude (and humans) working on this repo.

## Project

Robottikerho RC car on a Raspberry Pi 5. Today it drives one motor from the keyboard over SSH:
hold `W` = forward, `S` = backward, `Q` = quit.

Requirements live in OpenSpec. Read them before changing behaviour:

- `openspec/changes/motor-keyboard-drive/specs/motor-drive/spec.md` - what the drive must do
- `openspec/changes/motor-keyboard-drive/design.md` - why it is built this way
- `openspec/specs/` - accepted specs (after a change is archived)

### Motor drive rules (from the spec)

- Hold `W` -> forward, hold `S` -> backward.
- Speed ramps from 0 to 80 % over 1 s; switching direction restarts the ramp.
- No key for 0.6 s -> motor stops (terminals never report key release).
- `Q`, Ctrl+C, SSH drop (EOF / SIGHUP) and any error -> motor stopped and pins released.

## Code style

The code is read by first-year university students. Write for them.

- **Simple first.** Plain functions, `if`/`while`, standard library. No classes, decorators,
  frameworks or clever one-liners unless they clearly make the code shorter *and* easier.
- **Clear names.** `direction`, `held_time`, not `d`, `ht`.
- **Short but good docs.** Every file starts with a one-line docstring saying what it does and how
  to run it. Every function gets one line saying what it does. Comments explain *why*, not *what*.
- **Small.** One module per car part in `parts/`, wiring and loops in `logic/`.
  No new dependency for a few lines of code.
- **Safe.** Every program that drives a motor stops it in a `finally` block.

## Layout

| Path | What |
|---|---|
| `parts/` | One folder per car part (e.g. `parts/motor/actuator.py`) |
| `logic/` | Connects parts and runs the loop (`logic/drive.py`) |
| `tests/` | pytest tests, run with mock pins |
| `openspec/` | Specs, designs and tasks |
| `.githooks/` | Pre-commit hook that runs the tests |

## Tests

- Write the test first, see it fail, then write the code.
- Tests use gpiozero mock pins (`conftest.py`), so they run on any laptop.
- Run: `uv run pytest -q`. The pre-commit hook runs them and blocks a failing commit.

## Hardware

DFRobot DRI0041 driver, FIT0186 12 V motor. Pin numbers in code are GPIO (BCM), not physical.

| Pi physical pin | GPIO | Driver pin |
|---|---|---|
| 13 | 27 | IN1 |
| 15 | 22 | IN2 |
| 32 | 12 | ENA (PWM) |
| 1 | 3.3 V | +5V (logic reference) |
| 14 | GND | GND |

Motor power wires -> OUT1 / OUT2. Battery -> 9-24V / PGND. Encoder wires unused (5 V - never
connect straight to the Pi). Brake at least 0.1 s before reversing (datasheet).
