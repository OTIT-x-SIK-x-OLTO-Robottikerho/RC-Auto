# controller-drive Specification

## Purpose

Lets an operator drive the car from a game controller using the same roles as the keyboard, and guarantees the car stops and reports it when the controller disconnects.

## Requirements

### Requirement: Controller roles
The controller SHALL drive like a racing game: the drive trigger (R2) is the gas and the brake trigger (L2) slows down and reverses, both analog (pressed further = stronger). The left stick SHALL only steer: left/right is steer, up/down is ignored. The car SHALL only drive while R2 or L2 is pressed. The emergency-stop and quit buttons work as with the keyboard. Ramp, brake-before-reversing, emergency stop and stop on release are the same as with the keyboard.

#### Scenario: R2 drives forward
- **WHEN** the operator presses R2 halfway
- **THEN** the car drives forward at half of its top speed

#### Scenario: L2 alone reverses
- **WHEN** the car is standing still and the operator presses L2
- **THEN** the car drives backward, faster the further L2 is pressed

#### Scenario: L2 slows down
- **WHEN** the car drives forward with R2 fully pressed and the operator presses L2 halfway
- **THEN** the side speeds are half of what they were without L2

#### Scenario: L2 while driving forward reverses safely
- **WHEN** the car drives forward and the operator releases R2 and presses L2
- **THEN** the car brakes for at least 0.1 s before it drives backward

#### Scenario: Both triggers fully pressed
- **WHEN** the operator presses R2 and L2 fully
- **THEN** the car stops

#### Scenario: No trigger pressed
- **WHEN** neither R2 nor L2 is pressed and the stick is pushed in any direction
- **THEN** the car does not drive

#### Scenario: Trigger released while driving
- **WHEN** the operator releases R2 while driving and L2 is not pressed
- **THEN** the car stops as when a key is released

#### Scenario: Stick steers
- **WHEN** the operator presses R2 and pushes the stick fully left
- **THEN** the car steers as hard as it does with the left key held

#### Scenario: Small steer
- **WHEN** the operator presses R2 and pushes the stick a little to the left
- **THEN** the car curves left only a little

#### Scenario: Stick up and down
- **WHEN** the operator presses R2 and pushes the stick forward or backward only
- **THEN** the speed is set by R2 alone

#### Scenario: Stick inside deadzone
- **WHEN** the stick is pushed less than the deadzone in every direction
- **THEN** the stick counts as centred, with no steer

#### Scenario: Emergency stop button
- **WHEN** the operator presses the emergency-stop button while driving
- **THEN** the car stops and stays stopped as with the emergency-stop key

#### Scenario: Quit button
- **WHEN** the operator presses the quit button
- **THEN** both sides stop and the program exits

### Requirement: Keyboard and controller together
A role SHALL count as held when it is held on the keyboard or on the controller. The keyboard SHALL keep working when no controller is connected.

#### Scenario: Both sources
- **WHEN** the operator holds the forward key and presses R2 and pushes the stick left
- **THEN** the car curves left as if the forward and left keys were held

#### Scenario: Window loses focus while the controller drives
- **WHEN** the input window loses focus while R2 is pressed
- **THEN** the controller keeps driving, and releasing R2 or pressing the emergency-stop button stops the car as usual (focus loss only releases the keyboard keys)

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
After the controller reconnects, its inputs SHALL be ignored until the stick is inside the deadzone and neither R2 nor L2 is pressed (with the default layout), and a message saying the controller reconnected SHALL be printed once.

#### Scenario: Reconnect with stick held
- **WHEN** the controller reconnects while its stick is pushed to a side
- **THEN** the car does not drive from the controller until the stick is back inside the deadzone and both triggers are released

#### Scenario: Reconnect with R2 held
- **WHEN** the controller reconnects while R2 is pressed
- **THEN** the car does not drive from the controller until R2 is released

#### Scenario: Reconnect released
- **WHEN** the controller reconnects with everything released and the operator then presses R2
- **THEN** the car drives forward with a new ramp

### Requirement: Configurable controller mapping
The base layout is R2 as gas, L2 as brake and reverse, and the left stick as steering. How the controller drives SHALL be settings in `logic/config.py`, not fixed in the logic, so the operator can choose another layout: for each of the gas and the brake pedal an axis number, the value the axis reports when not pressed and the value when fully pressed (so a trigger, or a stick pushed one way, can be either pedal); the steer axis and its direction; the point where a pedal counts as pressed; the emergency-stop and quit buttons; the stick deadzone and the steering curve. Defaults: R2 axis 5 and L2 axis 2 (rest -1, full 1), steer axis 0 with right = right, emergency stop button 1, quit button 7. A deadzone outside 0 <= deadzone < 1, a curve exponent of 0 or less, a pedal threshold outside 0 <= threshold < 1, a pedal whose rest and full values are equal or outside -1..1, the same pedal setting for gas and brake, the steer axis also used by a pedal, or the same button for two roles SHALL stop the program at start with an error naming the setting.

#### Scenario: Default mapping
- **WHEN** the settings are not changed
- **THEN** R2 is the gas, L2 slows down and reverses, the left stick steers, button 1 is the emergency stop and button 7 quits

#### Scenario: Gas and brake on the stick
- **WHEN** the gas is set to the left stick pushed up and the brake to the same stick pushed down
- **THEN** pushing the stick up drives forward and pushing it down drives backward

#### Scenario: Changed deadzone
- **WHEN** the deadzone is set to 0.3 and the stick is pushed sideways to 0.2
- **THEN** the stick counts as centred

#### Scenario: Bad deadzone
- **WHEN** the deadzone is set to 1 or -0.1
- **THEN** the program refuses to start with an error naming the deadzone

#### Scenario: Bad pedal
- **WHEN** the gas pedal's rest and full values are the same
- **THEN** the program refuses to start with an error naming the gas setting

#### Scenario: Same button twice
- **WHEN** the emergency-stop and quit buttons are set to the same button
- **THEN** the program refuses to start with an error naming that button

#### Scenario: Steer axis on a pedal
- **WHEN** the steer axis is also the gas or brake axis
- **THEN** the program refuses to start with an error naming the steer axis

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
- **WHEN** the wheels are lifted and the operator drives with R2 and L2, steers with the stick, presses both buttons, and then switches off or unplugs the controller while holding R2
- **THEN** each wheel behaves as with the matching keys, and on disconnect all wheels stop and the message is shown
### Requirement: Controller disconnect stop
If the controller is lost (unplugged or turned off) while R2 or L2 is pressed, the car SHALL make an emergency stop, latched as with the emergency-stop key until every input is released. If it is lost with neither pedal pressed, only the controller's inputs SHALL be cancelled.

#### Scenario: Lost while driving with a key held
- **WHEN** the operator holds R2 and the forward key and the controller is unplugged
- **THEN** both sides stop and stay stopped until every key is released

#### Scenario: Lost while idle
- **WHEN** the operator holds only the forward key and the controller, with no pedal pressed, is unplugged
- **THEN** the car keeps driving from the key

### Requirement: Proportional stick steering
The stick values SHALL be scaled so that the deadzone edge gives 0 and a fully pushed stick gives 1, then shaped by a curve so small pushes give finer control than large ones. A fully pushed stick SHALL give the same steer as the steer key held. The pedals (R2 and L2) SHALL be scaled the same way: the rest value gives 0 and fully pressed gives 1.

#### Scenario: Between deadzone and full
- **WHEN** the stick is pushed halfway between the deadzone edge and full
- **THEN** the steer is more than 0 and less than half of the full steer

### Requirement: Keyboard and controller combined values
When the keyboard and the controller both drive, throttle and steer SHALL be the sum of the two sources, limited to -1..1. The trigger dead-man switch applies to the controller's values only, so the keyboard drives without pressing a trigger, and L2 never slows the keyboard.

#### Scenario: Keyboard without triggers
- **WHEN** neither trigger is pressed and the operator holds the forward key
- **THEN** the car drives forward

#### Scenario: Keyboard and stick same way
- **WHEN** the operator holds the left key and presses R2 and pushes the stick left
- **THEN** the steer is the full steer, not more
