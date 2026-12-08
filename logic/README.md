# logic

The car's logic: creates the parts from `parts/`, connects their inputs and outputs by name,
and runs them in a loop at a fixed rate (drive loop, modes, safety stops).

## Tests

Tests run on any machine with mock pins: `uv run pytest`.
They also run before every commit; enable the hook once per clone:

    git config core.hooksPath .githooks

## Keyboard drive

On the Pi over SSH, from the repo root:

    uv run python -m logic.drive

Hold `W` = forward, `S` = backward (ramps to 80 % in 1 s, stops 0.6 s after release), `Q` or Ctrl+C = quit.
Closing the SSH window also stops the motor. Wiring: GPIO 27 -> DRI0041 IN1, GPIO 22 -> IN2, GPIO 12 -> PWM, common GND.

Try it on a laptop without hardware:

    GPIOZERO_PIN_FACTORY=mock GPIOZERO_MOCK_PIN_CLASS=mockpwmpin uv run python -m logic.drive
