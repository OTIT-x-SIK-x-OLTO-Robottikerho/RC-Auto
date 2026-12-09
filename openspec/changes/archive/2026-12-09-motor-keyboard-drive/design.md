# Design

## Context

- Runs on the Raspberry Pi; the operator uses a laptop terminal over SSH.
- Hardware: FIT0186 12 V geared DC motor (brushed, with encoder - encoder unused here) on a DFRobot DRI0041 driver channel (inputs IN1, IN2, PWM; 3.3 V logic OK).
- Repo layout: `parts/` = one module per car part, `logic/` = wires parts and runs a fixed-rate loop (see `logic/README.md`).
- Requirements: see `specs/motor-drive/spec.md`.

## Goals / Non-Goals

**Goals:**
- Smallest code that meets the spec and can be tested without hardware.

**Non-Goals:**
- A generic part/wiring framework in `logic/` (wait until there is a second part).
- Hardware PWM, encoder reading, configurable keys or speeds.

## Decisions

### gpiozero `Motor(forward=27, backward=22, enable=12)` as the actuator
`parts/motor/actuator.py` only holds the pin constants and builds a `Motor`. gpiozero then PWMs IN1/IN2 and holds the driver's PWM pin HIGH; `motor.value = -1..1` sets direction and speed.
- Alternative: own class with direction on IN1/IN2 and PWM on the PWM pin (the old `DriverMotor`). More code for the same result.
- Alternative: `PhaseEnableMotor`. Rejected - it drives only one direction wire; the DRI0041 needs both.
- GPIO 12 is kept for PWM so a later switch to hardware PWM needs no rewiring.

### Release detection by key-repeat timeout
A terminal never reports key release. Holding a key sends repeats (first after ~0.5 s, then ~30/s). The loop remembers the time of the last `W`/`S`; if it is older than 0.6 s the command becomes 0. 0.6 s covers the initial repeat delay.
- Alternative: read raw input events (`evdev`). Rejected - needs a keyboard attached to the Pi, not SSH.

### Fixed-rate loop with a pure ramp function
Loop at 50 Hz in `logic/`: read all pending keys (non-blocking `select` on stdin in raw/cbreak mode via `termios`/`tty`), then set `motor.value = direction * 0.8 * min(1, held_time / 1.0)`. `held_time` resets when the direction changes or after a stop. The speed calculation is a small pure function so it can be unit tested without a terminal or pins.

### Stop paths
Main loop is wrapped in `try/finally` that calls `motor.close()` (stops motor, frees pins) and restores the terminal. `Q`, Ctrl+C (`KeyboardInterrupt`) and errors all pass through it. SSH drop: stdin returns EOF -> treated as quit; SIGHUP is turned into `SystemExit` so `finally` still runs. SIGTERM (`kill`, reboot, systemd stop) is handled the same way; without a handler Python would die without running `finally`.

### Testing
Tests are written first, one per spec scenario, and must fail before the code exists. The loop takes its key source and clock as inputs so tests can fake them. gpiozero's mock pin factory (`GPIOZERO_PIN_FACTORY=mock`) lets the actuator and loop run on a laptop. Tests run with `uv run --with pytest pytest` - no new project dependency. They are kept as regression tests and run before each commit by a git pre-commit hook in `.githooks/pre-commit` (versioned; enabled once per clone with `git config core.hooksPath .githooks`); a failing test blocks the commit.

## Risks / Trade-offs

- [Motor does not turn below ~20-30 % duty] -> first ~0.3 s of the ramp gives no motion; accepted, tune later.
- [Software PWM jitter / audible whine at gpiozero's 100 Hz default] -> acceptable for a first test; hardware PWM or a higher frequency later.
- [DRI0041 behaviour with IN1=IN2=LOW (brake vs coast) unknown] -> only changes how the ramp feels; check on the car.
- [Process killed with SIGKILL leaves pins in last state] -> cannot be caught; keep a hand near the power switch during tests.

## Migration Plan

None - new code. Rollback = stop the program / power off the driver.
