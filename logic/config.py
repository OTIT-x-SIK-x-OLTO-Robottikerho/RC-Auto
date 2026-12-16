"""Drive settings: edit the values here to tune the car. Checked at start by logic/drive.py."""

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

# Game controller. Numbers differ between controllers; check them on the bench.
controller_throttle_axis: int = 1                # stick axis for forward/backward
controller_throttle_up_is_negative: bool = True  # pygame reports stick up as -1
controller_steer_axis: int = 0                   # stick axis for left/right
controller_steer_right_is_negative: bool = False # set if this controller reports stick right as -1
controller_deadzone: float = 0.15                # stick pushes below this (0..1) count as centred
controller_curve_exponent: float = 2.0           # 1 = linear, more = finer control near the centre
controller_drive_axis: int = 5                   # R2 trigger axis; must be held to drive
controller_brake_axis: int = 2                   # L2 trigger axis; slows the car, fully pressed = stop
controller_trigger_rest: float = -1.0            # what a released trigger axis reports (-1 on many pads)
controller_trigger_threshold: float = 0.1        # how far (0..1) R2 must be pressed to count
controller_buttons: dict[str, int] = {"estop": 1, "quit": 7}  # role -> button number


def check_config() -> None:
    """Check the settings above and fail at start if one is invalid.

    Key names are compared without case, so "W" and "w" count as the same key.

    Raises:
        ValueError: Both inputs are switched off, a value is out of range, or two roles use the
            same key or controller button; the message names it.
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
    if not -1 <= controller_trigger_rest < 1:
        raise ValueError(f"controller_trigger_rest must be -1 or more and below 1, got {controller_trigger_rest}")
    if not 0 <= controller_trigger_threshold < 1:
        raise ValueError(
            f"controller_trigger_threshold must be 0 or more and below 1, got {controller_trigger_threshold}"
        )
    used_buttons: set[int] = set()
    for button in controller_buttons.values():
        if button in used_buttons:
            raise ValueError(f"controller button {button} is used for two roles")
        used_buttons.add(button)
