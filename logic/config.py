"""Drive settings: edit the values here to tune the car. Checked at start by logic/drive.py."""
from typing import NamedTuple


class AnalogInput(NamedTuple):
    """One controller axis used as a pedal (gas or brake).

    Attributes:
        axis (int): pygame axis number.
        rest (float): What the axis reports when the pedal is not pressed, -1..1.
        full (float): What the axis reports when the pedal is fully pressed, -1..1.
    """

    axis: int
    rest: float
    full: float


# Which inputs drive the car. Set one to False to drive with the other only.
use_keyboard: bool = True
use_controller: bool = True

max_speed: float = 0.4       # top speed of a side, 0..1 of full power
ramp_time: float = 1.0       # seconds from 0 to max_speed
steer_gain: float = 0.5      # how hard the left/right keys turn, 0 = no steering
brake_time: float = 0.15     # seconds a side brakes before it reverses; the driver needs >= 0.1
watchdog_time: float = 0.5   # seconds without a loop tick before both sides stop
loop_period: float = 0.02    # seconds per control loop (50 Hz)
pwm_frequency: int = 1000    # Hz on the IN1/IN2 pins

# The motors are mounted mirrored; set a side's flag if it spins backward on the forward key.
left_inverted: bool = False
right_inverted: bool = False

# Role -> pygame key name (lower case, e.g. "w", "space", "up").
keys: dict[str, str] = {
    "forward": "w",
    "backward": "s",
    "left": "a",
    "right": "d",
    "estop": "space",
    "quit": "q",
}

# Game controller. The base layout drives like a racing game: R2 = gas, L2 = brake and reverse,
# left stick = steer. Numbers differ between controllers; check them on the bench (jstest).
# Each pedal reads one axis: `rest` is what the axis reports when not pressed, `full` when fully pressed.
# Other layouts (change these lines to drive your way):
#   gas and brake on the left stick (up = gas, down = brake/reverse):
#       controller_gas = AnalogInput(axis=1, rest=0.0, full=-1.0)
#       controller_brake = AnalogInput(axis=1, rest=0.0, full=1.0)
#       controller_steer_axis = 3   # steer with the right stick instead
controller_gas: AnalogInput = AnalogInput(axis=5, rest=-1.0, full=1.0)    # R2
controller_brake: AnalogInput = AnalogInput(axis=2, rest=-1.0, full=1.0)  # L2: slows down, then reverses
controller_pedal_threshold: float = 0.1          # how far (0..1) a pedal must be pressed to count
controller_steer_axis: int = 0                   # stick axis for left/right
controller_steer_right_is_negative: bool = False # set if this controller reports stick right as -1
controller_deadzone: float = 0.15                # stick pushes below this (0..1) count as centred
controller_curve_exponent: float = 2.0           # 1 = linear, more = finer control near the centre
controller_buttons: dict[str, int] = {"estop": 1, "quit": 7}  # role -> button number


def check_config() -> None:
    """Check the settings above and fail at start if one is invalid.

    Key names are compared without case, so "W" and "w" count as the same key.

    Raises:
        ValueError: Both inputs are switched off, a value is out of range, or two roles use the
            same key, controller button or controller axis; the message names it.
    """
    if not use_keyboard and not use_controller:
        raise ValueError("use_keyboard and use_controller are both False: nothing can drive")
    if not 0 <= max_speed <= 1:
        raise ValueError(f"max_speed must be 0..1, got {max_speed}")
    if ramp_time <= 0:
        raise ValueError(f"ramp_time must be above 0, got {ramp_time}")
    if steer_gain < 0:
        raise ValueError(f"steer_gain must be 0 or more, got {steer_gain}")
    if brake_time < 0.1:
        raise ValueError(f"brake_time must be at least 0.1 s, got {brake_time}")
    if watchdog_time <= 0:
        raise ValueError(f"watchdog_time must be above 0, got {watchdog_time}")
    if not 0 < loop_period < watchdog_time:
        raise ValueError(f"loop_period must be above 0 and below watchdog_time, got {loop_period}")
    if pwm_frequency <= 0:
        raise ValueError(f"pwm_frequency must be above 0, got {pwm_frequency}")
    used_keys: set[str] = set()
    for key in keys.values():
        if key.lower() in used_keys:
            raise ValueError(f"key {key.lower()!r} is used for two roles")
        used_keys.add(key.lower())
    if not 0 <= controller_deadzone < 1:
        raise ValueError(f"controller_deadzone must be 0 or more and below 1, got {controller_deadzone}")
    if controller_curve_exponent <= 0:
        raise ValueError(f"controller_curve_exponent must be above 0, got {controller_curve_exponent}")
    if not 0 <= controller_pedal_threshold < 1:
        raise ValueError(f"controller_pedal_threshold must be 0 or more and below 1, got {controller_pedal_threshold}")
    for name, pedal in (("controller_gas", controller_gas), ("controller_brake", controller_brake)):
        if not -1 <= pedal.rest <= 1 or not -1 <= pedal.full <= 1 or pedal.rest == pedal.full:
            raise ValueError(f"{name} rest and full must be different values from -1 to 1, got {pedal}")
    if controller_gas == controller_brake:
        raise ValueError("controller_gas and controller_brake must not be the same pedal")
    if controller_steer_axis in (controller_gas.axis, controller_brake.axis):
        raise ValueError(f"controller_steer_axis {controller_steer_axis} is also used for gas or brake")
    used_buttons: set[int] = set()
    for button in controller_buttons.values():
        if button in used_buttons:
            raise ValueError(f"controller button {button} is used for two roles")
        used_buttons.add(button)
