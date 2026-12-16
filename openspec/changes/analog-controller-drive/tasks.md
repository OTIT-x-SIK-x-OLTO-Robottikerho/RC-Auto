# Tasks

## 1. Settings

- [x] 1.1 Replace `controller_threshold` in `logic/config.py` with `controller_deadzone` and `controller_curve_exponent`, add R2/L2 trigger settings (axis or button, rest value); extend `check_config`. Verify with new cases in `tests/test_config.py` (bad deadzone, duplicate buttons).

## 2. Controller input

- [x] 2.1 Write tests first in `tests/test_controller.py`: deadzone, curve (half push < half steer), full push = 1, R2 gate, L2 scaling, trigger rest value, re-arm needs R2 up. Verify they fail.
- [x] 2.2 Rewrite `held_roles()` in `logic/controller.py` to return throttle, steer, brake as numbers; keep connect/disconnect/re-arm. Verify `uv run pytest tests/test_controller.py` passes.

## 3. Mix and drive loop

- [x] 3.1 Write tests first in `tests/test_mix.py` and `tests/test_drive_loop.py`: keyboard values unchanged, sources add and limit to 1, keyboard drives without R2, brake scales both sides. Verify they fail.
- [x] 3.2 Change `mix()` and `read_inputs()` in `logic/drive.py` to take and return numbers (keyboard gives -1/0/1). Verify `uv run pytest -q` passes.

## 4. Docs and bench

- [x] 4.1 Update the README settings table and mapping notes (trigger axes vs buttons). Verify the documented setting names exist in `logic/config.py`.
- [ ] 4.2 Bench test with wheels lifted: R2 gate, small and full steer, L2 slowdown, unplug while driving. Verify each wheel behaves as the scenarios say.
