"""One side of the car with speed ramp and brake before reversing. Used by logic/drive.py."""

from logic import config
from parts.motor.actuator import SideMotors

FORWARD: int = 1
BACKWARD: int = -1
STOPPED: int = 0


class Side:
    """One side of the car (its motors on one driver), driven with a speed ramp and a brake.

    Call update() every loop with the mixed side value. Speed rises at most max_speed per
    ramp_time, drops at once, and a side brakes for brake_time before it changes direction.

    Attributes:
        motor (SideMotors): The side's front and rear wheel motors.
        speed (float): Current motor value, -max_speed..max_speed; negative = backward.
        last_direction (int): FORWARD or BACKWARD as last spun (kept after stopping), or STOPPED
            if it never spun.
        spun_at (float): Last time the motor was still spinning in last_direction; the brake
            time counts from here.
        last_tick (float): Time of the last update(); read by the watchdog.
    """

    def __init__(self, motor: SideMotors, now: float) -> None:
        """Start the side stopped at time now."""
        self.motor: SideMotors = motor
        self.speed: float = 0.0
        self.last_direction: int = STOPPED
        self.spun_at: float = now
        self.last_tick: float = now

    def update(self, value: float, now: float) -> None:
        """Move the motor one loop step toward value * max_speed.

        Value 0 brakes at once. A value with the opposite sign of the last spin keeps the side
        braked until brake_time has passed since it was braked, then it ramps up from 0.

        Args:
            value: Mixed side value, -1..1; negative = backward.
            now: Current time in seconds, not before the last update.

        Raises:
            gpiozero.GPIODeviceClosed: The motor is already closed.
        """
        # After a stall, go on ramping from where it was instead of jumping to the target.
        elapsed: float = min(now - self.last_tick, config.loop_period)
        self.last_tick = now
        if self.speed != 0:
            # The motor kept spinning since the last tick (or a stall), so the brake starts now at the earliest.
            self.spun_at = now
        target: float = value * config.max_speed
        direction: int = STOPPED
        if target > 0:
            direction = FORWARD
        elif target < 0:
            direction = BACKWARD
        reversing: bool = direction != STOPPED and direction == -self.last_direction
        if direction == STOPPED or (reversing and now - self.spun_at < config.brake_time):
            self.speed = 0.0
        else:
            current: float = abs(self.speed) if self.speed * direction > 0 else 0.0
            step: float = config.max_speed / config.ramp_time * elapsed
            self.speed = direction * min(abs(target), current + step)
            self.last_direction = direction
        self.motor.value = self.speed

    def stop(self, now: float) -> None:
        """Brake the side at once (IN1 = IN2 = 0); safe to call from the watchdog thread.

        Args:
            now: Current time in seconds; a spinning side's brake time counts from here.

        Raises:
            gpiozero.GPIODeviceClosed: The motor is already closed.
        """
        if self.speed != 0:
            self.spun_at = now
        self.speed = 0.0
        self.motor.stop()
