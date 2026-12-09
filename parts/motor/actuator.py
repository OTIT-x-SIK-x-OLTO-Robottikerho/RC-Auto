"""Drive motor on the DRI0041 driver (FIT0186 geared DC motor). Used by logic/drive.py."""
from gpiozero import Motor

# BCM pin numbers, named after the DRI0041 pins they connect to.
IN1: int = 27
IN2: int = 22
PWM: int = 12


def make_motor() -> Motor:
    """Create the drive motor on the DRI0041 pins.

    gpiozero PWMs IN1/IN2 and holds PWM high. Set `motor.value` to -1..1 for direction and
    speed (negative = backward); call `motor.close()` to stop it and free the pins.

    Returns:
        The motor, stopped.

    Raises:
        gpiozero.GPIOPinInUse: The pins are already used by another motor that is not closed.
    """
    return Motor(forward=IN1, backward=IN2, enable=PWM)
