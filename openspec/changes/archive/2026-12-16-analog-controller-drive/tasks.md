# Tasks

## 1. Settings

- [x] 1.1 In `logic/config.py` replace the stick throttle and trigger settings with `controller_gas` and `controller_brake` (`AnalogInput(axis, rest, full)`) and `controller_pedal_threshold`, keep `controller_steer_axis`, `controller_deadzone` and `controller_curve_exponent`; `check_config` refuses a bad deadzone, curve, threshold, bad or identical pedals, the steer axis on a pedal, and duplicate buttons. Verify with cases in `tests/test_config.py`.

## 2. Controller input

- [x] 2.1 Write tests first in `tests/test_controller.py`: R2 alone = analog forward, L2 alone = analog backward, both = difference, neither = stop even with the stick pushed, stick up/down ignored, deadzone, curve (half push < half steer), full push = 1, trigger rest value, re-arm needs stick centred and both triggers up, an emergency stop when the controller is lost while a pedal is pressed (none when idle), a changed layout. Verify they fail.
- [x] 2.2 Change `read_pad()` in `logic/controller.py`: throttle = R2 - L2, steer from the stick, dead-man switch. Verify `uv run pytest tests/test_controller.py` passes.

## 3. Mix and drive loop

- [x] 3.1 Tests in `tests/test_mix.py` and `tests/test_drive_loop.py`: keyboard values unchanged, sources add and limit to 1, keyboard drives without triggers. Verify they pass.
- [x] 3.2 `mix()` and `read_inputs()` in `logic/drive.py` take numbers (keyboard gives -1/0/1); no `brake` argument. Verify `uv run pytest -q` passes.

## 4. Docs and bench

- [x] 4.1 Update `README.md` and `logic/README.md` settings table and mapping notes (R2 gas, L2 brake/reverse, stick steers, axes only). Verify the documented setting names exist in `logic/config.py`.
- [x] 4.2 Bench test with wheels lifted: R2 gas, L2 slow and reverse, small and full steer, neither trigger = stop, unplug while R2 is pressed (emergency stop) and while idle. Verify each wheel behaves as the scenarios say.
