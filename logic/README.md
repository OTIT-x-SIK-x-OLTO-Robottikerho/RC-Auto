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
A game controller works together with the keyboard: R2 = gas, L2 = slow down and reverse (both analog),
left stick = steer, button 1 = emergency stop, button 7 = quit. If it disconnects while a pedal is pressed,
the car makes an emergency stop; otherwise its inputs are just cancelled within one loop. A message is
printed; after a reconnect, release everything once to drive again.
Keys, controller mapping, speeds and timings are in `config.py`.

Try it on a laptop without hardware:

    GPIOZERO_PIN_FACTORY=mock GPIOZERO_MOCK_PIN_CLASS=mockpwmpin uv run python -m logic.drive
