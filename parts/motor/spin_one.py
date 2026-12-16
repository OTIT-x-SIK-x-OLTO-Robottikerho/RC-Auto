"""Spin one driver channel forward then backward: uv run python -m parts.motor.spin_one PWM IN1 IN2 (GPIO numbers)."""
import sys
import time

from gpiozero import Motor

pwm_pin: int = int(sys.argv[1])
in1_pin: int = int(sys.argv[2])
in2_pin: int = int(sys.argv[3])

motor: Motor = Motor(forward=in1_pin, backward=in2_pin, enable=pwm_pin)
try:
    print("forward 30% for 2 s")
    motor.value = 0.3
    time.sleep(2)
    print("backward 30% for 2 s")
    motor.value = -0.3
    time.sleep(2)
finally:
    motor.close()
