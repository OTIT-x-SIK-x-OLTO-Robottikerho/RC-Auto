"""Spin one driver channel forward then backward: uv run python -m parts.motor.spin_one IN1 IN2 [PWM] (GPIO numbers; leave PWM out if it is not wired)."""
import sys
import time

from gpiozero import Motor

in1_pin: int = int(sys.argv[1])
in2_pin: int = int(sys.argv[2])
pwm_pin: int | None = int(sys.argv[3]) if len(sys.argv) > 3 else None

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
