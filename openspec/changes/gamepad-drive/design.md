# Design

## Context

- After `wasd-skid-steer-drive`, `logic/drive.py` runs a loop that takes a `read_keys() -> set[str] | None` function. The set holds key names, and the loop looks roles up through `config.keys`. `logic/keyboard.py` opens a pygame window and reads held keys.
- A game controller adds a second input source. When it disconnects, pygame keeps the last known axis and button values in the `Joystick` object, so reading them blindly would keep the car driving.

## Goals / Non-Goals

**Goals:**
- Reuse mix, ramp, brake, emergency stop and loop unchanged. The controller only produces held roles.
- Stop within one tick of a disconnect, and print a message once per disconnect or reconnect.
- Testable without hardware, using a fake pygame.

**Non-Goals:**
- Analog throttle or steering (proportional speed). This could come later by changing `mix` to take values instead of a set.
- More than one controller, rumble, or button remapping at runtime.

## Decisions

### Controller output is a set of held roles
`read_controller(...)` returns the roles it holds, mapped to the configured key names (for example `{"w", "a"}`), so the loop and `mix` stay as they are. The loop's input function returns `keyboard_held | controller_held`. If either source signals quit (`None`, or the quit role), the program quits.
- Alternative: give the loop a second input argument. Rejected: more change for the same result.

### Connection check each tick
Each call first handles `JOYDEVICEREMOVED` and `JOYDEVICEADDED` (the keyboard reader already pumps the events, so the controller reader reads them from the same event list). It then checks that a controller is open and that `pygame.joystick.get_count()` is above 0 (pygame-ce has no `Joystick.get_attached()`). If no controller is connected, it returns an empty set. Its last values are never read.
- Both the event and the count check are used, because an event can be missed. The check is cheap.

### One-shot messages and reconnect latch
A small `Controller` class holds: the `pygame` joystick (or `None`), `connected: bool` and `armed: bool`.
- **Disconnect:** while `connected` is true, it prints "controller disconnected - controller inputs cancelled" to stderr, then sets `connected = False` and `armed = False`.
- **Reconnect:** it opens the joystick, prints "controller reconnected - release all inputs to drive", and sets `connected = True`. It stays unarmed until a tick with nothing held, then sets `armed = True`. This is the same idea as the emergency-stop re-arm.
- **At start:** if no controller is found, it prints "no controller found - keyboard only" once and stays ready for a hot-plug.

### Settings
These go in `logic/config.py`:
- `controller_throttle_axis = 1` and `controller_throttle_up_is_negative = True` (pygame reports stick up as -1).
- `controller_steer_axis = 0` and `controller_steer_right_is_negative = False` (pygame reports stick right as +1; some controllers differ).
- `controller_threshold = 0.5`.
- `controller_buttons = {"estop": 1, "quit": 7}`.
- `use_keyboard = True` and `use_controller = True`: switch an input off. With the keyboard off, its emergency-stop and quit keys still count, so the car can always be stopped from the Pi.

`check_config()` adds a check that 0 < threshold < 1 and that no two roles share a button, and refuses both input switches off. Button numbers differ between controllers, so the bench test confirms the defaults.

### Event sharing
`pygame.event.get()` empties the queue, so only one place may call it. The keyboard reader is changed to return the events it read along with the keys (or the loop gets the events once and passes them to both readers). The design picks the second option: `main` builds one input function that gets the events once and hands them to both readers. The pure functions take the events as an argument.

## Risks / Trade-offs

- **The OS may report the disconnect late** (for example, a Bluetooth timeout of a few seconds), so the controller count stays above 0 until then. Mitigation: the bench test measures the delay. The emergency-stop button and the keyboard still work. If the delay is too long, add a "no input change for N s while moving" timeout later.
- **Joystick needs its own subsystem:** pygame needs `pygame.joystick.init()` (it is not started by `display.init()` alone). `open_window()` will call it.
- **Default button numbers may not match the team's controller.** Mitigation: they are settings, and the bench test checks them.
