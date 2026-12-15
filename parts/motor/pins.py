"""GPIO (BCM) pin numbers of the two DRI0041 drivers (left and right side). Used by actuator.py."""

# Comments give the physical header pin. PWM is software PWM, so any GPIO works.
LEFT_PWM: int = 17  # pin 11
LEFT_IN1: int = 27  # pin 13
LEFT_IN2: int = 22  # pin 15

RIGHT_PWM: int = 23  # pin 16
RIGHT_IN1: int = 24  # pin 18
RIGHT_IN2: int = 25  # pin 22
