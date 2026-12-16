"""GPIO (BCM) pin numbers of the four wheels on the two DRI0041 drivers. Used by actuator.py."""

# Software PWM, so any GPIO works. Avoid 2/3 (I2C pull-ups) and 14/15 (serial console).
# The left wheels have a PWM (enable) pin; the right wheels' enable is held high on the driver,
# so speed is set on IN1/IN2 alone (None = no pin). The rear right IN1/IN2 are swapped on purpose:
# that wheel is wired so it spun backward on the forward signal.
FRONT_LEFT_PWM: int = 23  # pin 16
FRONT_LEFT_IN1: int = 24  # pin 18
FRONT_LEFT_IN2: int = 25  # pin 22

REAR_LEFT_PWM: int = 17  # pin 11
REAR_LEFT_IN1: int = 27  # pin 13
REAR_LEFT_IN2: int = 22  # pin 15

FRONT_RIGHT_PWM: int | None = None
FRONT_RIGHT_IN1: int = 6  # pin 31
FRONT_RIGHT_IN2: int = 16  # pin 36

REAR_RIGHT_PWM: int | None = None
REAR_RIGHT_IN1: int = 26  # pin 37
REAR_RIGHT_IN2: int = 13  # pin 33
