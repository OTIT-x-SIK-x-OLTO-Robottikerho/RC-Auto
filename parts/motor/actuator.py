"""Side motors on the DRI0041 drivers (a front and a rear wheel per side). Used by logic/drive.py."""
from gpiozero import Motor

from parts.motor import pins


class SideMotors:
    """The front and rear wheel of one side of the car, always driven together.

    It has the same `value`, `stop()` and `close()` as one gpiozero Motor, so the drive code does
    not care that a side has two wheels.

    Attributes:
        motors (list[Motor]): The side's wheels, front first.
    """

    def __init__(self, motors: list[Motor]) -> None:
        """Group the wheels of one side."""
        self.motors: list[Motor] = motors

    @property
    def value(self) -> float:
        """Return the speed of the side, -1..1 (negative = backward)."""
        return self.motors[0].value

    @value.setter
    def value(self, value: float) -> None:
        """Set the same speed on every wheel of the side."""
        for motor in self.motors:
            motor.value = value

    @property
    def closed(self) -> bool:
        """Return True once the side's wheels are closed."""
        return all(motor.closed for motor in self.motors)

    def stop(self) -> None:
        """Brake every wheel of the side."""
        for motor in self.motors:
            motor.stop()

    def close(self) -> None:
        """Stop every wheel and free its pins."""
        for motor in self.motors:
            motor.close()


def make_wheel(in1: int, in2: int, pwm: int | None, inverted: bool, pwm_frequency: int) -> Motor:
    """Create one wheel's motor on its driver pins.

    gpiozero PWMs IN1/IN2 and holds PWM high (if the wheel has a PWM pin). Set `motor.value` to
    -1..1 for direction and speed (negative = backward); 0 sets IN1 = IN2 = 0 (brake).

    Args:
        in1: GPIO of the driver's IN1 for this wheel.
        in2: GPIO of the driver's IN2 for this wheel.
        pwm: GPIO of the enable pin, or None if the driver holds it high.
        inverted: Swap IN1 and IN2, for a motor mounted mirrored, so forward still means forward.
        pwm_frequency: PWM frequency of IN1/IN2 in Hz. Must be above 0.

    Returns:
        The motor, stopped.

    Raises:
        gpiozero.GPIOPinInUse: The pins are already used by another motor that is not closed.
    """
    if inverted:
        in1, in2 = in2, in1
    motor: Motor = Motor(forward=in1, backward=in2, enable=pwm)
    motor.forward_device.frequency = pwm_frequency
    motor.backward_device.frequency = pwm_frequency
    return motor


def make_motor(side: str, inverted: bool, pwm_frequency: int) -> SideMotors:
    """Create the motors for one side of the car (front and rear wheel) on that side's pins.

    Args:
        side: "left" or "right".
        inverted: Swap IN1 and IN2 on both wheels, for a side mounted mirrored.
        pwm_frequency: PWM frequency of IN1/IN2 in Hz. Must be above 0.

    Returns:
        Both wheels of the side, stopped.

    Raises:
        ValueError: side is not "left" or "right".
        gpiozero.GPIOPinInUse: The pins are already used by another motor that is not closed.
    """
    if side == "left":
        front: Motor = make_wheel(pins.FRONT_LEFT_IN1, pins.FRONT_LEFT_IN2, pins.FRONT_LEFT_PWM, inverted, pwm_frequency)
        rear: Motor = make_wheel(pins.REAR_LEFT_IN1, pins.REAR_LEFT_IN2, pins.REAR_LEFT_PWM, inverted, pwm_frequency)
    elif side == "right":
        front = make_wheel(pins.FRONT_RIGHT_IN1, pins.FRONT_RIGHT_IN2, pins.FRONT_RIGHT_PWM, inverted, pwm_frequency)
        rear = make_wheel(pins.REAR_RIGHT_IN1, pins.REAR_RIGHT_IN2, pins.REAR_RIGHT_PWM, inverted, pwm_frequency)
    else:
        raise ValueError(f"side must be 'left' or 'right', got {side!r}")
    return SideMotors([front, rear])
