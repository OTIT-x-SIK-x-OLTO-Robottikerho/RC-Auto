# controller-drive Specification

## Purpose

Lets an operator drive the car from a game controller using the same roles as the keyboard, and guarantees the car stops and reports it when the controller disconnects.

## Requirements

### Requirement: Controller roles
The controller SHALL drive the same roles as the keyboard: forward, backward, left, right, emergency stop and quit. A stick direction counts as held when the stick is pushed past the configured threshold in that direction. All drive behaviour (mix, ramp, brake, emergency stop, stop on release) is the same as with the keyboard.

#### Scenario: Stick forward
- **WHEN** the operator pushes the drive stick forward past the threshold
- **THEN** the car drives as if the forward key were held

#### Scenario: Stick forward and left
- **WHEN** the operator pushes the drive stick forward and left, both past the threshold
- **THEN** the car curves left as if the forward and left keys were held

#### Scenario: Stick inside threshold
- **WHEN** the drive stick is pushed less than the threshold in every direction
- **THEN** no drive role is held by the controller

#### Scenario: Emergency stop button
- **WHEN** the operator presses the emergency-stop button while driving
- **THEN** the car stops and stays stopped as with the emergency-stop key

#### Scenario: Quit button
- **WHEN** the operator presses the quit button
- **THEN** both sides stop and the program exits

### Requirement: Keyboard and controller together
A role SHALL count as held when it is held on the keyboard or on the controller. The keyboard SHALL keep working when no controller is connected.

#### Scenario: Both sources
- **WHEN** the operator holds the forward key and pushes the stick left
- **THEN** the car curves left as if the forward and left keys were held

#### Scenario: Window loses focus while the controller drives
- **WHEN** the input window loses focus while the stick is pushed
- **THEN** the controller keeps driving, and releasing the stick or pressing the emergency-stop button stops the car as usual (focus loss only releases the keyboard keys)

#### Scenario: No controller
- **WHEN** the program starts without a controller connected
- **THEN** it prints that no controller was found and the keyboard drives the car

### Requirement: Connection check every tick
On every control loop tick the program SHALL check that the controller is still connected. When it is not, all controller inputs SHALL be treated as released in that same tick and a message saying the controller disconnected SHALL be printed once (not on every tick).

#### Scenario: Controller disconnects while driving
- **WHEN** the controller disconnects while the stick is held forward and no key is held
- **THEN** both sides stop within one loop period and "controller disconnected" is printed once

#### Scenario: Stuck last input
- **WHEN** the controller disconnects and its last reported state still shows the stick forward
- **THEN** that state is ignored and the car does not drive from it

#### Scenario: Keyboard still held during disconnect
- **WHEN** the controller disconnects while the forward key is also held on the keyboard
- **THEN** the car keeps following the keyboard and the message is still printed

### Requirement: Reconnect re-arm
After the controller reconnects, its inputs SHALL be ignored until all of them have been released at least once, and a message saying the controller reconnected SHALL be printed once.

#### Scenario: Reconnect with stick held
- **WHEN** the controller reconnects while its stick is held forward
- **THEN** the car does not drive from the controller until the stick returns inside the threshold

#### Scenario: Reconnect released
- **WHEN** the controller reconnects with all inputs released and the operator then pushes the stick forward
- **THEN** the car drives forward with a new ramp

### Requirement: Configurable controller mapping
The stick axes for throttle and steering, the axis directions, the emergency-stop and quit buttons, and the stick threshold SHALL be settings in the settings file (`logic/config.py`), not fixed in the logic. Defaults: left stick (axis 1 throttle with up = forward, axis 0 steering with right = right), emergency stop button 1, quit button 7, threshold 0.5. A threshold outside 0 < threshold < 1, or the same button for two roles, SHALL stop the program at start with an error naming the value.

#### Scenario: Default mapping
- **WHEN** the settings are not changed
- **THEN** the left stick drives and steers, button 1 is the emergency stop and button 7 quits

#### Scenario: Changed threshold
- **WHEN** the threshold is set to 0.8 and the stick is pushed forward to 0.6
- **THEN** forward is not held

#### Scenario: Bad threshold
- **WHEN** the threshold is set to 0 or 1.2
- **THEN** the program refuses to start with an error naming the threshold

#### Scenario: Same button twice
- **WHEN** the emergency-stop and quit buttons are set to the same button
- **THEN** the program refuses to start with an error naming that button

### Requirement: Input switches
The settings file SHALL have one on/off switch per input, `use_keyboard` and `use_controller`, both on by default. An input that is switched off SHALL not drive the car. The keyboard emergency-stop and quit keys, and closing the window, SHALL work even with `use_keyboard` off, so the car can always be stopped. Both switches off SHALL stop the program at start with an error.

#### Scenario: Controller only
- **WHEN** `use_keyboard` is off and the operator holds the forward key
- **THEN** the car does not move

#### Scenario: Keyboard stop with keyboard off
- **WHEN** `use_keyboard` is off, the controller drives forward and the operator presses the emergency-stop key
- **THEN** both sides stop at once

#### Scenario: Keyboard only
- **WHEN** `use_controller` is off and the operator pushes the stick forward
- **THEN** the car does not move

#### Scenario: Both off
- **WHEN** `use_keyboard` and `use_controller` are both off
- **THEN** the program refuses to start with an error

### Requirement: Controller bench acceptance
Controller driving SHALL be verified on the real car with the wheels lifted before floor use.

#### Scenario: Bench test
- **WHEN** the wheels are lifted and the operator drives each stick direction, presses both buttons, and then switches off or unplugs the controller while holding the stick forward
- **THEN** each wheel behaves as with the matching keys, and on disconnect all wheels stop and the message is shown
