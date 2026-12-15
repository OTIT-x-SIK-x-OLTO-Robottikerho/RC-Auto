"""Side motors on the DRI0041 drivers (two FIT0186 motors per side). Used by logic/drive.py."""
from gpiozero import Motor

from parts.motor import pins


def make_motor(side: str, inverted: bool, pwm_frequency: int) -> Motor:
    """Create the motor for one side of the car on that side's driver pins.

    gpiozero PWMs IN1/IN2 and holds PWM high. Set `motor.value` to -1..1 for direction and
    speed (negative = backward); 0 sets IN1 = IN2 = 0 (brake). Call `motor.close()` to stop it
    and free the pins.

    Args:
        side: "left" or "right".
        inverted: Swap IN1 and IN2, for a motor mounted mirrored, so forward still means forward.
        pwm_frequency: PWM frequency of IN1/IN2 in Hz. Must be above 0.

    Returns:
        The motor, stopped.

    Raises:
        ValueError: side is not "left" or "right".
        gpiozero.GPIOPinInUse: The pins are already used by another motor that is not closed.
    """
    forward_pin: int
    backward_pin: int
    enable_pin: int
    if side == "left":
        forward_pin = pins.LEFT_IN1
        backward_pin = pins.LEFT_IN2
        enable_pin = pins.LEFT_PWM
    elif side == "right":
        forward_pin = pins.RIGHT_IN1
        backward_pin = pins.RIGHT_IN2
        enable_pin = pins.RIGHT_PWM
    else:
        raise ValueError(f"side must be 'left' or 'right', got {side!r}")
    if inverted:
        old_forward_pin: int = forward_pin
        forward_pin = backward_pin
        backward_pin = old_forward_pin
    motor: Motor = Motor(forward=forward_pin, backward=backward_pin, enable=enable_pin)
    motor.forward_device.frequency = pwm_frequency
    motor.backward_device.frequency = pwm_frequency
    return motor
