# CLAUDE.md

Guidance for Claude (and humans) working on this repo.

## Project

Robottikerho RC car on a Raspberry Pi 5. Four motors on two drivers (left side, right side),
driven with WASD from a small pygame window on the Pi desktop (keyboard or remote desktop).

Requirements live in OpenSpec. Read them before changing behaviour:

- `openspec/specs/motor-drive/spec.md` - what the drive must do
- `openspec/changes/archive/2026-12-09-motor-keyboard-drive/design.md` - why it is built this way
- `openspec/changes/` - changes in progress

### Motor drive rules (from the spec)

- Keys by role, set in `logic/config.py` (defaults: `W`/`S` forward/backward, `A`/`D` steer,
  `Space` emergency stop, `Q` quit). Every tunable value lives there, not in the logic.
- Steering mixes throttle and steer into left/right side speeds; a steer key alone pivots.
- Speed ramps up to max speed (default 40 %) over 1 s and drops at once; a side brakes
  >= 0.1 s before it reverses.
- Release, forward+backward, focus loss or a stalled loop (watchdog) -> stop.
- `Q`, closing the window, Ctrl+C, SIGTERM and any error -> both sides stopped and pins released.

## Code style

The code is read by first-year university students. Write for them.

- **Simple first.** Plain functions, `if`/`while`, standard library. Use a class when it is
  useful (state that belongs together, a fake for tests). No decorators, frameworks or clever
  one-liners unless they clearly make the code shorter *and* easier.
- **Clear names.** `direction`, `held_time`, not `d`, `ht`.
- **Explicit types.** Type hints on every function signature and every variable
  (`direction: int = STOPPED`). Split tuple assignments so each name gets its own type.
- **Docs.** Every file starts with a one-line docstring saying what it does and how to run it.
  Functions and classes follow the templates in [Documentation](#documentation).
  Comments explain *why*, not *what*.
- **Small.** One module per car part in `parts/`, wiring and loops in `logic/`.
  No new dependency for a few lines of code.

## Documentation

### Class
```python
class Name:
    """<What it is, in one sentence>, <key property, e.g. ordering or constraints>.

    <How it is used / main capabilities.>

    Attributes:
        <name> (<type>): <Meaning>.
    """
```

### Function / method
```python
def name(param: Type) -> ReturnType:
    """<One-line summary of what the function does.>

    <Details: behaviour, edge cases (None, empty, duplicates), side effects.>

    <Notes/warnings for callers, e.g. shared references, invariants to keep.>

    Args:
        <param>: <Meaning>. <Constraints, e.g. "Must not be None.">

    Returns:
        <What is returned, including the empty/None/not-found case.>

    Raises:
        <Exception>: <When it is raised.>
    """
```

Rules:
- Docstrings must be the first statement under `def`/`class` (triple quotes, never `#` comments)
  so VS Code/Pylance shows them on hover.
- First line = short summary ending with a period; blank line before details.
- Always state None handling, empty-case behaviour and the return value on failure.
- Use type hints in the signature; don't repeat types in `Args` unless they add information.
- List every parameter under `Args`, and add `Returns` (unless the function returns None) and
  `Raises` for each exception.
- Trivial functions: summary line + `Returns` only.
- Small helpers: a one-line docstring is enough.

## Error handling

- Raise exceptions on invalid input or failed setup (GPIO missing, out-of-range speed).
  Fail loudly at startup.
- Catch errors centrally in the main control loop, not in every function. On error: print it to
  stderr and stop the motors. (Proper logging comes later.)
- The car must never keep driving after a crash: wrap the main loop in `try/finally` and stop the
  motors in `finally`. Also handle SIGINT (Ctrl+C) and SIGTERM.
  ```python
  try:
      run()
  finally:
      motor.close()
  ```
- Don't use exceptions for normal events in the hot loop (e.g. no key pressed): return `""`/`None`
  and handle it.
- No bare `except:` or `except Exception: pass`. Catch specific errors (`OSError`, `ValueError`, ...)
  and print the rest.
- List every exception a function raises in its docstring `Raises:` section.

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

## Hardware facts for code

- DFRobot DRI0041 driver, FIT0186 12 V motor.
- Pin numbers in code are GPIO (BCM), set only in `parts/motor/pins.py`.
- Two drivers, each with two channels. Each side of the car (left, right) drives a front and a rear
  wheel together. Pins are set in `parts/motor/pins.py` (GPIO BCM, header pin in brackets):

  | Wheel | IN1 | IN2 | PWM (enable) |
  |---|---|---|---|
  | Front left | 24 (18) | 25 (22) | 23 (16) |
  | Rear left | 27 (13) | 22 (15) | 17 (11) |
  | Front right | 16 (36) | 6 (31) | none |
  | Rear right | 26 (37) | 13 (33) | none |

- The right wheels' channels have no PWM wire: the driver holds their enable high, and speed is set
  by PWM on IN1/IN2. IN1/IN2 of the right wheels are swapped in `pins.py` because of how they are
  wired, so a positive value drives forward.
- Pick GPIOs carefully. Avoid 2/3 (I2C pull-ups), 14/15 (serial console, busy) and 0-8 (pulled high at
  boot: a wheel without a PWM pin would run before the program starts; GPIO 6 is used for front
  right IN2, so check it does not creep when the program is not running).
- Check one wheel on any three pins with the wheels lifted: `uv run python -m parts.motor.spin_one IN1 IN2 [PWM]`.
- Encoder outputs are 5 V: reading them needs a level shifter (matters when encoder code comes).
