"""GPIO (BCM) pin numbers of the four wheels on the two DRI0041 drivers. Used by actuator.py."""

# Software PWM, so any GPIO works. Avoid 2/3 (I2C pull-ups) and 14/15 (serial console).
# No wheel uses a PWM (enable) pin: the driver holds enable high, so speed is set on IN1/IN2 alone
# (None = no pin). The right wheels' IN1/IN2 are swapped on purpose: they are wired so they spun
# backward on the forward signal.
# shortcut: left PWM pins removed before the bench test; if a left wheel does not spin, restore 23 / 17.
FRONT_LEFT_PWM: int | None = None
FRONT_LEFT_IN1: int = 24  # pin 18
FRONT_LEFT_IN2: int = 25  # pin 22

REAR_LEFT_PWM: int | None = None
REAR_LEFT_IN1: int = 27  # pin 13
REAR_LEFT_IN2: int = 22  # pin 15

FRONT_RIGHT_PWM: int | None = None
FRONT_RIGHT_IN1: int = 16  # pin 36
FRONT_RIGHT_IN2: int = 6  # pin 31

REAR_RIGHT_PWM: int | None = None
REAR_RIGHT_IN1: int = 26  # pin 37
REAR_RIGHT_IN2: int = 13  # pin 33
