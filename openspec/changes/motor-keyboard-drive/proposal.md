# Proposal

## Why

The car has no working drive code after the reset (the old `parts/motor/actuator.py` was removed). The first milestone is to make the drive motor spin forward and backward from the keyboard, so the motor, driver wiring and control loop can be tested on the real car.

## What Changes

- New motor actuator in `parts/motor/` built on gpiozero `Motor`, wired to the DRI0041 driver (FIT0186 geared DC motor).
- New keyboard drive program in `logic/` that runs on the Pi and is used from a laptop over SSH:
  - hold `W` = forward, hold `S` = backward, ramping from 0 to 80 % speed over 1 s
  - releasing the key stops the motor
  - `Q` / Ctrl+C quits; any exit or crash stops the motor
- Out of scope: steering, encoder feedback, ramp-down, adjustable speed, gamepad/network control.

## Capabilities

### New Capabilities
- `motor-drive`: Keyboard hold-to-drive control of the drive motor, including speed ramp, release stop and safe shutdown.

### Modified Capabilities
<!-- none -->

## Impact

- Code: `parts/motor/` (actuator), `logic/` (drive loop + keyboard input).
- Dependencies: none new; uses existing `gpiozero` (+ `lgpio` on the Pi).
- Hardware: Pi GPIO 27 → DRI0041 IN1, GPIO 22 → IN2, GPIO 12 → PWM; common GND between Pi and driver.
