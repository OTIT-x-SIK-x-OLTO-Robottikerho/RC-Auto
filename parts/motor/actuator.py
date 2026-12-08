"""Drive motor on the DRI0041 driver (FIT0186 geared DC motor)."""
from gpiozero import Motor

IN1, IN2, PWM = 27, 22, 12  # BCM pins -> DRI0041 IN1, IN2, PWM


def make_motor():
    # gpiozero PWMs IN1/IN2 and holds PWM high; value -1..1 = direction and speed.
    return Motor(forward=IN1, backward=IN2, enable=PWM)
