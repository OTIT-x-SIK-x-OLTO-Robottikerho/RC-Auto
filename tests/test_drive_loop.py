"""Tests for the keyboard drive loop with a fake clock. Run: uv run pytest -q tests/test_drive_loop.py"""
import signal
from collections.abc import Callable

import pytest
from gpiozero import Motor

from logic.drive import exit_on_signal, run
from parts.motor.actuator import make_motor

# A script says which keys are pressed at a given time ("" = none, None = input closed).
KeyScript = Callable[[float], str | None]


class FakeCar:
    """Fake clock and key source for run(), recording the motor value at every loop.

    The clock only moves when run() calls sleep(), so tests are fast and exact.

    Attributes:
        time (float): Current fake time in seconds.
        motor (Motor): Motor driven by run().
        script (KeyScript): Gives the keys pressed at a given time.
        history (list[tuple[float, float]]): (time, motor value) at every loop.
    """

    def __init__(self, motor: Motor, script: KeyScript) -> None:
        """Start the fake clock at 0 with an empty history."""
        self.time: float = 0.0
        self.motor: Motor = motor
        self.script: KeyScript = script
        self.history: list[tuple[float, float]] = []

    def now(self) -> float:
        """Return the fake time."""
        return self.time

    def sleep(self, seconds: float) -> None:
        """Move the fake clock forward without waiting."""
        self.time += seconds

    def keys(self) -> str | None:
        """Record the motor value, then return the scripted keys for now."""
        self.history.append((self.time, self.motor.value))
        return self.script(self.time)

    def value_at(self, time: float) -> float:
        """Return the first recorded motor value at or after the given time.

        Raises:
            StopIteration: Nothing was recorded at or after that time.
        """
        return next(value for record_time, value in self.history if record_time >= time)


def drive(script: KeyScript) -> tuple[Motor, FakeCar]:
    """Run the drive loop on a new motor with the given key script.

    Returns:
        The (now closed) motor and the fake with its history.
    """
    motor: Motor = make_motor()
    fake: FakeCar = FakeCar(motor, script)
    run(motor, fake.keys, fake.now, fake.sleep)
    return motor, fake


def hold(key: str, until: float, then: str | None = "q") -> KeyScript:
    """Return a script that holds key until the given time, then sends then."""
    return lambda time: key if time < until else then


def test_hold_w_drives_forward() -> None:
    """Holding W ramps up to +80 %."""
    _, fake = drive(hold("w", 2))
    assert fake.value_at(0.55) == pytest.approx(0.4, abs=0.05)
    assert fake.value_at(1.5) == pytest.approx(0.8)


def test_hold_s_drives_backward() -> None:
    """Holding S ramps up to -80 %."""
    _, fake = drive(hold("s", 2))
    assert fake.value_at(1.5) == pytest.approx(-0.8)


def test_w_to_s_restarts_ramp() -> None:
    """Switching from W to S starts the ramp again from 0."""
    _, fake = drive(lambda time: "w" if time < 2 else "s" if time < 4 else "q")
    assert fake.value_at(2.05) == pytest.approx(0, abs=0.1)
    assert fake.value_at(2.55) == pytest.approx(-0.4, abs=0.05)


def test_no_key_for_06s_stops() -> None:
    """No key for 0.6 s stops the motor."""
    _, fake = drive(lambda time: "w" if time < 1 else "" if time < 3 else "q")
    assert fake.value_at(1.5) > 0
    assert fake.value_at(1.7) == 0


def test_eof_stops_and_closes() -> None:
    """Closed input (SSH drop) stops the motor and frees the pins."""
    motor, _ = drive(hold("w", 1, then=None))
    assert motor.closed


def test_q_stops_and_exits() -> None:
    """Q stops the motor and ends the loop at once."""
    motor, fake = drive(hold("w", 1))
    assert motor.closed
    assert fake.time < 1.1


def test_exception_stops_motor_and_releases_pins() -> None:
    """An error in the loop still stops the motor and frees the pins."""
    def crash_after_1s(time: float) -> str:
        """Press W, then raise an error after 1 s."""
        if time >= 1:
            raise RuntimeError("boom")
        return "w"

    motor: Motor = make_motor()
    fake: FakeCar = FakeCar(motor, crash_after_1s)
    with pytest.raises(RuntimeError):
        run(motor, fake.keys, fake.now, fake.sleep)
    assert motor.closed
    make_motor().close()  # pins free again


def test_sigterm_exits() -> None:
    """SIGTERM raises SystemExit, so main()'s finally stops the motor."""
    with pytest.raises(SystemExit):
        exit_on_signal(signal.SIGTERM, None)
