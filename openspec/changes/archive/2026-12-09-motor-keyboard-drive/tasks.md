# Tasks

## 1. Tests first (mock pins, no hardware)

- [x] 1.1 Write failing actuator tests with `GPIOZERO_PIN_FACTORY=mock`: `value = 0.5` -> IN1 PWM 0.5, IN2 0; `-0.5` -> IN1 0, IN2 PWM 0.5; `0` -> both 0; `close()` releases pins
- [x] 1.2 Write failing speed-function tests: 0 s -> 0, 0.5 s -> ~0.4, 2 s -> 0.8, backward gives negative sign
- [x] 1.3 Write failing loop tests with fake keys, fake clock and mock pins: hold `W` -> forward, hold `S` -> backward, `W`->`S` restarts ramp from 0, no key for 0.6 s -> stop, stdin EOF -> stop and `close()`, `Q` -> stop and exit, exception in loop -> motor stopped and pins released
- [x] 1.4 Verify all tests run with `uv run --with pytest pytest` and fail only because the code is missing
- [x] 1.5 Add `.githooks/pre-commit` that runs `uv run --with pytest pytest` with `GPIOZERO_PIN_FACTORY=mock`, enable it with `git config core.hooksPath .githooks`, and note the setup command in `logic/README.md`; verify a commit is blocked while the 1.x tests fail

## 2. Motor actuator

- [x] 2.1 Create `parts/motor/actuator.py` with pin constants (IN1=27, IN2=22, PWM=12) and a function returning gpiozero `Motor(forward=27, backward=22, enable=12)`; verify 1.1 tests pass

## 3. Keyboard drive loop

- [x] 3.1 Add the pure speed function (direction, held time -> value, 0..0.8 over 1 s) in `logic/`; verify 1.2 tests pass
- [x] 3.2 Add the 50 Hz loop (raw-mode stdin, `W`/`S` hold, 0.6 s release timeout, ramp restart), taking key source and clock as inputs so tests can fake them; verify 1.3 drive/release tests pass
- [x] 3.3 Add stop paths: `Q`, Ctrl+C, EOF, SIGHUP, SIGTERM and errors all run `motor.close()` and restore the terminal; verify remaining 1.3 tests pass
- [x] 3.4 Document how to run it (`uv run python -m ...` on the Pi over SSH, keys, wiring) in `logic/README.md`; verify the command runs as written with `GPIOZERO_PIN_FACTORY=mock` on the laptop

## 4. On-car check

- [x] 4.1 On the Pi with wheels off the ground: hold `W`/`S` and confirm spin direction, ~1 s ramp to 80 %, stop on release, stop on `Q`, and stop when the SSH window is closed
