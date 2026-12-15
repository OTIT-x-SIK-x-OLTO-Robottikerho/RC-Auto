# Spec Delta

## MODIFIED Requirements

### Requirement: Speed ramp
When a side starts moving from standstill, its speed SHALL start at 0 and rise at a fixed rate of at most the configured maximum speed per ramp time (default 40 % per 1 second) until it reaches its target speed. Target speed is the mixed side value times the configured maximum speed (default 40 % of full power), so a lower target is reached sooner. Lowering the target SHALL apply at once, without a ramp.

#### Scenario: Ramp up
- **WHEN** the operator has held the forward key for 0.5 s with the defaults
- **THEN** both sides run at about 20 % forward

#### Scenario: Ramp capped
- **WHEN** the operator has held the forward key for 2 s with the defaults
- **THEN** both sides run at 40 % forward

#### Scenario: Lower target reached sooner
- **WHEN** the operator has held the left key only for 0.5 s with the defaults
- **THEN** each side runs at 20 % (its full target), the left side backward and the right side forward

#### Scenario: Direction change restarts ramp
- **WHEN** the operator switches from holding the forward key to holding the backward key
- **THEN** both sides brake, then ramp up from 0 in the backward direction

### Requirement: Stop on release
The car SHALL stop (brake, power 0) as soon as no drive key is held, and whenever the forward and backward keys are held together, whatever steering keys are also held.

#### Scenario: Key released
- **WHEN** the operator releases the last held drive key
- **THEN** both sides stop within one loop period

#### Scenario: Window loses focus
- **WHEN** the input window loses keyboard focus while a key is held
- **THEN** all held keys are treated as released and the car stops

#### Scenario: Connection lost
- **WHEN** the remote desktop session that shows the input window drops while a key is held, so the window loses focus or is closed
- **THEN** the car stops

#### Scenario: Forward and backward together
- **WHEN** the operator holds the forward and backward keys at the same time
- **THEN** the car stops

#### Scenario: Forward, backward and a steering key
- **WHEN** the operator holds the forward, backward and left keys at the same time
- **THEN** the car stops and does not pivot

### Requirement: Safe exit
All drive outputs (both sides) SHALL be stopped and the GPIO pins released whenever the program ends: on the quit key, on closing the input window, on Ctrl+C (SIGINT), on SIGTERM, or on an unexpected error.

#### Scenario: Quit key
- **WHEN** the operator presses the quit key
- **THEN** both sides stop and the program exits

#### Scenario: Quit during emergency stop
- **WHEN** the operator presses the quit key while the emergency stop is latched
- **THEN** the program exits

#### Scenario: Window closed
- **WHEN** the operator closes the input window while driving
- **THEN** both sides stop and the program exits

#### Scenario: Terminated
- **WHEN** the program receives SIGTERM (e.g. `kill`, reboot or systemd stop) while driving
- **THEN** both sides stop and the program exits

#### Scenario: Crash
- **WHEN** the program raises an unexpected error while driving
- **THEN** both sides stop before the program exits

## REMOVED Requirements

### Requirement: Hold to drive forward
**Reason**: Tied to a fixed `W` key; replaced by "Drive forward" that uses the configured forward key.
**Migration**: See "Drive forward" and "Configurable keys".

### Requirement: Hold to drive backward
**Reason**: Tied to a fixed `S` key; replaced by "Drive backward" that uses the configured backward key.
**Migration**: See "Drive backward" and "Configurable keys".

## ADDED Requirements

### Requirement: Drive forward
While the forward key is held, both sides of the car SHALL spin forward.

#### Scenario: Forward key held
- **WHEN** the operator holds the forward key only
- **THEN** the left and right sides both spin forward at the same speed

### Requirement: Drive backward
While the backward key is held, both sides of the car SHALL spin backward.

#### Scenario: Backward key held
- **WHEN** the operator holds the backward key only
- **THEN** the left and right sides both spin backward at the same speed


### Requirement: Configurable keys
The keys for forward, backward, left, right, emergency stop and quit SHALL be set in the settings, not fixed in the driving logic. The defaults are `W`, `S`, `A`, `D`, `Space` and `Q`. Every other requirement refers to these keys by role.

#### Scenario: Default keys
- **WHEN** the settings are not changed
- **THEN** `W` drives forward, `S` backward, `A` left, `D` right, `Space` is the emergency stop and `Q` quits

#### Scenario: Changed keys
- **WHEN** the forward key is set to `I` and the operator holds `I`
- **THEN** the car drives forward and `W` does nothing

#### Scenario: Same key twice
- **WHEN** two roles are set to the same key
- **THEN** the program refuses to start with an error naming that key

### Requirement: Held-key input
The car SHALL be driven from the set of keys currently held on a keyboard, so several keys can be held at once and key release is known at once.

#### Scenario: Two keys held
- **WHEN** the operator holds the forward and left keys together
- **THEN** both keys count as held until each is released

### Requirement: Steering mix
The car SHALL turn by running its two sides at different speeds. Throttle (forward key = +1, backward key = -1, both or neither = 0) and steer (right key = +1, left key = -1, both or neither = 0) are in the range -1..1. Side values are `left = throttle + steer_gain * steer` and `right = throttle - steer_gain * steer`, divided by the larger of 1 and the biggest absolute side value, so neither side exceeds 1.0 and the ratio between sides is kept. The steering strength `steer_gain` defaults to 0.5.

#### Scenario: Forward and left
- **WHEN** the operator holds the forward and left keys with the defaults
- **THEN** both sides spin forward and the right side runs at 3 times the speed of the left side, so the car curves left

#### Scenario: Forward and right
- **WHEN** the operator holds the forward and right keys with the defaults
- **THEN** both sides spin forward and the left side runs at 3 times the speed of the right side, so the car curves right

#### Scenario: Never above full power
- **WHEN** the mix of any key combination gives a side value above 1.0
- **THEN** both sides are scaled down together so the larger one is 1.0

#### Scenario: Opposing steering keys
- **WHEN** the operator holds the forward, left and right keys
- **THEN** the car drives straight forward

### Requirement: Reverse steering convention
While reversing (backward key held), the steer sign SHALL be inverted so the rear of the car swings toward the pressed side, like a car with its wheel turned that way.

#### Scenario: Backward and left
- **WHEN** the operator holds the backward and left keys with the defaults
- **THEN** both sides spin backward, the right side runs at 3 times the speed of the left side, and the rear swings to the left

#### Scenario: Backward and right
- **WHEN** the operator holds the backward and right keys with the defaults
- **THEN** both sides spin backward, the left side runs at 3 times the speed of the right side, and the rear swings to the right

### Requirement: Pivot in place
While the left or right key is held without the forward or backward key, the car SHALL turn on the spot with the sides spinning in opposite directions at equal speed.

#### Scenario: Left key only
- **WHEN** the operator holds the left key only
- **THEN** the left side spins backward, the right side spins forward, and the car pivots left

#### Scenario: Right key only
- **WHEN** the operator holds the right key only
- **THEN** the left side spins forward, the right side spins backward, and the car pivots right

### Requirement: Emergency stop
Pressing the emergency-stop key SHALL stop the car at once and keep it stopped until every key has been released.

#### Scenario: Emergency stop while driving
- **WHEN** the operator presses the emergency-stop key while holding the forward key
- **THEN** both sides stop and stay stopped even though the forward key is still held

#### Scenario: Re-arm
- **WHEN** the operator has released all keys after an emergency stop and then holds the forward key
- **THEN** the car drives forward again with a new ramp

### Requirement: Loop watchdog
If the control loop has not completed a tick for longer than the configured watchdog time (default 0.5 s), both sides SHALL be stopped, even while the loop itself is stuck.

#### Scenario: Loop stalls
- **WHEN** the control loop stops ticking for longer than the watchdog time while a key is held
- **THEN** both sides stop

### Requirement: Brake before reversing
Before a side changes spin direction, it SHALL be braked for the configured brake time (default 0.15 s, never less than 0.1 s) and then ramp up from 0 in the new direction. The brake time is counted from the last moment the side spun in the old direction, so it also applies when the keys were briefly released in between.

#### Scenario: Pivot after forward
- **WHEN** the operator moves from holding the forward key to holding the left key only, so the left side must change from forward to backward
- **THEN** the left side brakes for at least the brake time before it spins backward

#### Scenario: Tap forward then backward
- **WHEN** the operator taps the forward key, releases it, and holds the backward key 0.05 s later
- **THEN** both sides stay braked until the brake time has passed since they last spun forward, then ramp up backward

#### Scenario: Brake time floor
- **WHEN** the configured brake time is below 0.1 s
- **THEN** the program refuses to start with an error

### Requirement: Configurable parameters
These values SHALL be settings and not hard-coded in the driving logic: maximum speed, ramp time, steering strength, brake time, watchdog time, PWM frequency (default about 1 kHz), and an inverted flag for each side because the motors are mounted mirrored. Invalid values SHALL stop the program at start with an error that names the value.

#### Scenario: Changed max speed
- **WHEN** the maximum speed is set to 50 % and the operator holds the forward key for 2 s
- **THEN** both sides run at 50 % forward

#### Scenario: Inverted side
- **WHEN** a side's inverted flag is set and the car is told to go forward
- **THEN** that side's motors spin the opposite electrical direction so the car still drives forward

#### Scenario: Out-of-range value
- **WHEN** the maximum speed is set above 100 %, or the ramp time or watchdog time is 0 or negative
- **THEN** the program refuses to start with an error naming that value

### Requirement: One settings file
Every setting (keys, speeds, timings, inversion flags, controller mapping) SHALL live in one settings file, `logic/config.py`, and nowhere else. GPIO pin numbers are wiring, not settings, and stay in `parts/motor/pins.py`. Each setting SHALL be one line with a comment saying what it does, so a team member can change a value without reading the logic. The settings SHALL be checked when the program starts; a new value takes effect at the next start.

#### Scenario: Change a setting
- **WHEN** an operator changes `max_speed` in `logic/config.py` and restarts the program
- **THEN** the car uses the new value and no other file needed editing

#### Scenario: Broken setting
- **WHEN** a value in the settings file is invalid
- **THEN** the program refuses to start and names the setting to fix

### Requirement: Bench and floor acceptance
Each key combination SHALL be verified on the real car, first on the bench with the wheels lifted and then on the floor.

#### Scenario: Bench test
- **WHEN** the wheels are lifted and the operator presses each of forward, backward, forward+left, forward+right, backward+left, backward+right, left, right, forward+backward, forward+backward+left and the emergency-stop key
- **THEN** each wheel spins as the matching scenario above describes, and releasing all keys stops all wheels

#### Scenario: Floor test
- **WHEN** the car is on the floor and the operator drives each combination at the default speed
- **THEN** the car moves as described, and releasing all keys stops it quickly
