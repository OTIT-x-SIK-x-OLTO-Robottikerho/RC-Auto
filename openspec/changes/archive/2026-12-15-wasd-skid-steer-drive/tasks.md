# Tasks

## 1. Settings

- [x] 1.1 Add `logic/config.py` with the settings (including the key map and `watchdog_time`) and `check_config()`; write tests first (defaults, bad max speed, ramp time <= 0, brake time < 0.1, watchdog time <= 0, duplicate key) and verify `uv run pytest -q` passes
- [x] 1.2 Move the speed/ramp values out of `logic/drive.py` into the config and verify no literal tuning numbers remain there (grep)

## 2. Mixing

- [x] 2.1 Add `mix()` (keys by role) with a table test for forward, backward, forward+left, forward+right, backward+left, backward+right, left, right, forward+backward, forward+backward+left (stops), forward+left+right; also test a remapped forward key and the normalization case; verify the tests pass

## 3. Sides: ramp and brake

- [x] 3.1 Add a `Side` class (ramp, brake before reverse, estop-stop) with tests using a fake clock for ramp up, cap, lower target reached sooner, direction change, brake time and tap-forward-then-backward (brake counted from the last forward spin); verify the tests pass
- [x] 3.2 Add `parts/motor/pins.py` with left and right PWM/IN1/IN2 placeholder numbers marked `TODO: confirm wiring`; update `parts/motor/actuator.py` to build left and right `Motor`s from those pins and from PWM frequency and inverted flag in the config; verify with mock-pin tests (inverted side swaps pins)

## 4. Input and loop

- [x] 4.1 Add pygame to `pyproject.toml` and an input function returning the held-key set, clearing it on focus loss, and signalling quit on `Q` or window close; verify with an injected fake in tests
- [x] 4.2 Rewrite the `logic/drive.py` loop on top of input, `mix`, `Side` and `Space` estop latch; remove the terminal/SSH reading code and SIGHUP handling; verify loop tests for release, W+S, estop re-arm, Q during estop and safe exit (Q, SIGTERM, crash) pass
- [x] 4.3 Add the watchdog (`watchdog_expired()` plus a background thread that stops both sides); write tests first with a fake clock (fresh tick -> keep driving, tick older than `watchdog_time` -> stop) and verify they pass

## 5. Docs and hardware check

- [x] 5.1 Update `CLAUDE.md` (project and motor drive rules; pins only in `parts/motor/pins.py`), `logic/README.md` and the `motor-drive` spec Purpose; verify no mention of SSH driving remains
- [ ] 5.2 Before power-on, replace the placeholder pins in `parts/motor/pins.py` with the real wiring and remove the TODO; then bench test with wheels lifted for every key combination in the spec, and confirm the driver brake state; disconnect the remote desktop while holding forward and confirm the car stops; record results in the PR
- [ ] 5.3 Floor test at the default speed, and confirm a pivot starts on the floor (if not, raise max speed or add a minimum-power setting); record results in the PR

## Workflow follow-up

- Archive the change after the bench and floor tests pass.
