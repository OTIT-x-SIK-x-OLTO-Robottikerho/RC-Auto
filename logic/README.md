# logic

The car's logic: creates the parts from `parts/`, connects their inputs and outputs by name,
and runs them in a loop at a fixed rate (drive loop, modes, safety stops).

## Tests

Tests run on any machine with mock pins: `uv run pytest`.
They also run before every commit; enable the hook once per clone:

    git config core.hooksPath .githooks

## Keyboard drive

Needs a desktop session on the Pi (keyboard attached or remote desktop). From the repo root:

    uv run python -m logic.drive

Click the small window, then hold `W`/`S` = forward/backward, `A`/`D` = steer (alone: turn on
the spot), `Space` = emergency stop (release all keys to re-arm), `Q`, closing the window or
Ctrl+C = quit. Releasing the keys or leaving the window stops the car.
Keys, speeds and timings are in `config.py`.

Try it on a laptop without hardware:

    GPIOZERO_PIN_FACTORY=mock GPIOZERO_MOCK_PIN_CLASS=mockpwmpin uv run python -m logic.drive
