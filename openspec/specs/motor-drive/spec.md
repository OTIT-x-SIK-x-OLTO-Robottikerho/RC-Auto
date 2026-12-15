# motor-drive Specification

## Purpose

Lets an operator drive the car's two sides with WASD differential steering from a keyboard (in a window on the Pi desktop), with a gentle speed ramp, brake before reversing and a guaranteed stop.

## Requirements

### Requirement: Hold to drive forward
While the forward key (`W`) is held, the motor SHALL spin forward.

#### Scenario: W held
- **WHEN** the operator holds `W`
- **THEN** the motor spins forward

### Requirement: Hold to drive backward
While the backward key (`S`) is held, the motor SHALL spin backward.

#### Scenario: S held
- **WHEN** the operator holds `S`
- **THEN** the motor spins backward

### Requirement: Speed ramp
When a drive key starts being held, motor speed SHALL start at 0 and rise linearly to 80 % of maximum over 1 second, then stay at 80 % while the key is held.

#### Scenario: Ramp up
- **WHEN** the operator has held `W` for 0.5 s
- **THEN** the motor speed is about 40 % forward

#### Scenario: Ramp capped
- **WHEN** the operator has held `W` for 2 s
- **THEN** the motor speed is 80 % forward

#### Scenario: Direction change restarts ramp
- **WHEN** the operator switches from holding `W` to holding `S`
- **THEN** the speed restarts from 0 and ramps up in the backward direction

### Requirement: Stop on release
The motor SHALL stop when no drive key has been received for 0.6 seconds.

#### Scenario: Key released
- **WHEN** the operator releases `W`
- **THEN** the motor stops within 0.6 s plus one loop period

#### Scenario: Connection lost
- **WHEN** the SSH connection drops while a key is held
- **THEN** the motor stops

### Requirement: Safe exit
The motor SHALL be stopped and the GPIO pins released whenever the program ends: on `Q`, on Ctrl+C (SIGINT), on SIGTERM, or on an unexpected error.

#### Scenario: Quit key
- **WHEN** the operator presses `Q`
- **THEN** the motor stops and the program exits

#### Scenario: Terminated
- **WHEN** the program receives SIGTERM (e.g. `kill`, reboot or systemd stop) while driving
- **THEN** the motor stops and the program exits

#### Scenario: Crash
- **WHEN** the program raises an unexpected error while driving
- **THEN** the motor stops before the program exits
