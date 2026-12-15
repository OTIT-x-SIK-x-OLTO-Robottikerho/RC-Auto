"""One side of the car with speed ramp and brake before reversing. Used by logic/drive.py."""
from gpiozero import Motor

from logic import config

FORWARD: int = 1
BACKWARD: int = -1
STOPPED: int = 0


class Side:
    """One side of the car (its motors on one driver), driven with a speed ramp and a brake.

    Call update() every loop with the mixed side value. Speed rises at most max_speed per
    ramp_time, drops at once, and a side brakes for brake_time before it changes direction.

    Attributes:
        motor (Motor): The side's motor.
        speed (float): Current motor value, -max_speed..max_speed; negative = backward.
        last_direction (int): FORWARD or BACKWARD as last spun (kept after stopping), or STOPPED
            if it never spun.
        spun_at (float): Last time the side spun in last_direction.
        last_tick (float): Time of the last update(); read by the watchdog.
    """

    def __init__(self, motor: Motor, now: float) -> None:
        """Start the side stopped at time now."""
        self.motor: Motor = motor
        self.speed: float = 0.0
        self.last_direction: int = STOPPED
        self.spun_at: float = now
        self.last_tick: float = now

    def update(self, value: float, now: float) -> None:
        """Move the motor one loop step toward value * max_speed.

        Value 0 brakes at once. A value with the opposite sign of the last spin keeps the side
        braked until brake_time has passed since it last spun, then it ramps up from 0.

        Args:
            value: Mixed side value, -1..1; negative = backward.
            now: Current time in seconds, not before the last update.
        """
        # After a stall, go on ramping from where it was instead of jumping to the target.
        elapsed: float = min(now - self.last_tick, config.loop_period)
        self.last_tick = now
        target: float = value * config.max_speed
        direction: int = FORWARD if target > 0 else BACKWARD if target < 0 else STOPPED
        reversing: bool = direction != STOPPED and direction == -self.last_direction
        if direction == STOPPED or (reversing and now - self.spun_at < config.brake_time):
            self.speed = 0.0
        else:
            current: float = abs(self.speed) if self.speed * direction > 0 else 0.0
            step: float = config.max_speed / config.ramp_time * elapsed
            self.speed = direction * min(abs(target), current + step)
            self.last_direction = direction
            self.spun_at = now
        self.motor.value = self.speed

    def stop(self) -> None:
        """Brake the side at once (IN1 = IN2 = 0); safe to call from the watchdog thread.

        Raises:
            gpiozero.GPIODeviceClosed: The motor is already closed.
        """
        self.speed = 0.0
        self.motor.stop()
