"""Hardware check: forward 4 s, brake, backward 4 s. Run: uv run python -m parts.motor.spin"""
from time import sleep

from parts.motor.actuator import make_motor

motor = make_motor()
try:
    motor.forward(0.5)
    sleep(4)
    motor.stop()
    sleep(0.5)  # DRI0041 wants >=0.1 s brake before reversing
    motor.backward(0.5)
    sleep(4)
finally:
    motor.close()
