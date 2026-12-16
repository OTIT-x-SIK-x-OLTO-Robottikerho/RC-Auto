# Spec Delta

## MODIFIED Requirements

### Requirement: Controller roles
The controller SHALL drive with the left stick as analog values: up/down is throttle (up = forward) and left/right is steer. The car SHALL only drive while the drive trigger (R2) is held. The brake trigger (L2) SHALL slow the car down in proportion to how far it is pressed. The emergency-stop and quit buttons work as with the keyboard. Ramp, brake-before-reversing, emergency stop and stop on release are the same as with the keyboard.

#### Scenario: Stick forward with R2
- **WHEN** the operator holds R2 and pushes the stick forward
- **THEN** the car drives forward

#### Scenario: Stick forward without R2
- **WHEN** R2 is not held and the stick is pushed forward
- **THEN** the car does not drive

#### Scenario: R2 released while driving
- **WHEN** the operator releases R2 while driving
- **THEN** the car stops as when a key is released

#### Scenario: Small steer
- **WHEN** the operator holds R2 and pushes the stick forward and a little to the left
- **THEN** the car curves left only a little

#### Scenario: Full steer
- **WHEN** the operator holds R2 and pushes the stick fully left
- **THEN** the car steers as hard as it does with the left key held

#### Scenario: Stick inside deadzone
- **WHEN** the stick is pushed less than the deadzone in every direction
- **THEN** the stick counts as centred, with no throttle and no steer

#### Scenario: L2 slows down
- **WHEN** the car drives forward and the operator presses L2 halfway
- **THEN** the side speeds are half of what they were without L2

#### Scenario: L2 fully pressed
- **WHEN** the operator presses L2 fully while driving
- **THEN** the car stops

#### Scenario: Emergency stop button
- **WHEN** the operator presses the emergency-stop button while driving
- **THEN** the car stops and stays stopped as with the emergency-stop key

#### Scenario: Quit button
- **WHEN** the operator presses the quit button
- **THEN** both sides stop and the program exits

### Requirement: Reconnect re-arm
After the controller reconnects, its inputs SHALL be ignored until the stick is inside the deadzone and R2 is not held, and a message saying the controller reconnected SHALL be printed once.

#### Scenario: Reconnect with stick held
- **WHEN** the controller reconnects while its stick is pushed forward
- **THEN** the car does not drive from the controller until the stick is back inside the deadzone and R2 is released

#### Scenario: Reconnect with R2 held
- **WHEN** the controller reconnects while R2 is held
- **THEN** the car does not drive from the controller until R2 is released

#### Scenario: Reconnect released
- **WHEN** the controller reconnects with everything released and the operator then holds R2 and pushes the stick forward
- **THEN** the car drives forward with a new ramp

### Requirement: Configurable controller mapping
The stick axes for throttle and steering, the axis directions, the R2 and L2 trigger axes and their rest values, the emergency-stop and quit buttons, the stick deadzone and the steering curve SHALL be settings in `logic/config.py`, not fixed in the logic. Defaults: left stick (axis 1 throttle with up = forward, axis 0 steering with right = right), emergency stop button 1, quit button 7. A deadzone outside 0 <= deadzone < 1, or the same button for two roles, SHALL stop the program at start with an error naming the value.

#### Scenario: Default mapping
- **WHEN** the settings are not changed
- **THEN** the left stick drives and steers, R2 gates, L2 slows, button 1 is the emergency stop and button 7 quits

#### Scenario: Changed threshold
- **WHEN** the threshold (deadzone) is set to 0.3 and the stick is pushed to 0.2
- **THEN** the stick counts as centred

#### Scenario: Bad threshold
- **WHEN** the threshold (deadzone) is set to 1 or -0.1
- **THEN** the program refuses to start with an error naming the deadzone

#### Scenario: Same button twice
- **WHEN** the emergency-stop and quit buttons are set to the same button
- **THEN** the program refuses to start with an error naming that button

## ADDED Requirements

### Requirement: Proportional stick steering
The stick values SHALL be scaled so that the deadzone edge gives 0 and a fully pushed stick gives 1, then shaped by a curve so small pushes give finer control than large ones. A fully pushed stick SHALL give the same steer as the steer key held.

#### Scenario: Between deadzone and full
- **WHEN** the stick is pushed halfway between the deadzone edge and full
- **THEN** the steer is more than 0 and less than half of the full steer

### Requirement: Keyboard and controller combined values
When the keyboard and the controller both drive, throttle and steer SHALL be the sum of the two sources, limited to -1..1. The R2 gate and L2 slowdown apply to the controller's values only, so the keyboard drives without R2.

#### Scenario: Keyboard without R2
- **WHEN** R2 is not held and the operator holds the forward key
- **THEN** the car drives forward

#### Scenario: Keyboard and stick same way
- **WHEN** the operator holds the left key and R2 and pushes the stick left
- **THEN** the steer is the full steer, not more
