"""Drive settings: edit the values here to tune the car. Checked at start by logic/drive.py."""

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


def check_config() -> None:
    """Check the settings above and fail at start if one is invalid.

    Key names are compared without case, so "W" and "w" count as the same key.

    Raises:
        ValueError: A value is out of range, or two roles use the same key; the message names it.
    """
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
