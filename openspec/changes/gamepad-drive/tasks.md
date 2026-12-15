# Tasks

## 1. Settings

- [x] 1.1 Add controller settings (throttle/steer axes, up-is-negative flag, threshold, estop/quit buttons) to `logic/config.py` and extend `check_config()`; write tests first (defaults valid, threshold 0 and 1.2 refused, same button twice refused) and verify `uv run pytest -q` passes
- [x] 1.2 Add `use_keyboard` / `use_controller` switches; with the keyboard off keep only its emergency-stop and quit keys; refuse both off in `check_config()`; tests first (keyboard off ignores forward key but stops on the estop key, controller off ignores the stick, both off refused)

## 2. Controller input

- [x] 2.1 Add the stick/button to held-roles mapping with tests using a fake joystick: stick forward, forward+left, inside threshold, changed threshold 0.8 vs 0.6, estop button, quit button
- [x] 2.2 Add the `Controller` class with the per-tick connection check (removed/added events and `pygame.joystick.get_count()`), one-shot disconnect/reconnect/no-controller messages and the reconnect latch; test with a fake: disconnect while forward -> empty set and one message over many ticks, stale last state ignored, reconnect with stick held -> ignored until released, reconnect released -> drives

## 3. Loop wiring

- [x] 3.1 Read pygame events once per tick and feed both keyboard and controller readers; merge held sets and quit; call `pygame.joystick.init()` in `open_window()`; verify loop tests: controller disconnect stops within one loop, keyboard keeps driving during a disconnect, keyboard works with no controller
- [x] 3.2 Update `README.md` and `logic/README.md` with the controller mapping and the disconnect behaviour

## 4. Hardware check

- [ ] 4.1 Bench test with wheels lifted: every stick direction, both buttons, confirm the default axis/button numbers for the team's controller (update the settings if they differ), then click away from the window while the stick drives and check that releasing the stick and the emergency-stop button still stop the car, then unplug / switch off the controller while holding forward and record the stop delay and message in the PR
