import pytest

from logic.drive import run
from parts.motor.actuator import make_motor


class Fake:
    """Fake clock + key source: script(t) gives the keys pressed at time t."""

    def __init__(self, motor, script):
        self.t, self.motor, self.script, self.log = 0.0, motor, script, []

    def now(self):
        return self.t

    def sleep(self, dt):
        self.t += dt

    def keys(self):
        self.log.append((self.t, self.motor.value))
        return self.script(self.t)

    def value_at(self, t):
        return next(v for tt, v in self.log if tt >= t)


def drive(script):
    motor = make_motor()
    fake = Fake(motor, script)
    run(motor, fake.keys, fake.now, fake.sleep)
    return motor, fake


def hold(key, until, then="q"):
    return lambda t: key if t < until else then


def test_hold_w_drives_forward():
    _, fake = drive(hold("w", 2))
    assert fake.value_at(0.55) == pytest.approx(0.4, abs=0.05)
    assert fake.value_at(1.5) == pytest.approx(0.8)


def test_hold_s_drives_backward():
    _, fake = drive(hold("s", 2))
    assert fake.value_at(1.5) == pytest.approx(-0.8)


def test_w_to_s_restarts_ramp():
    _, fake = drive(lambda t: "w" if t < 2 else "s" if t < 4 else "q")
    assert fake.value_at(2.05) == pytest.approx(0, abs=0.1)
    assert fake.value_at(2.55) == pytest.approx(-0.4, abs=0.05)


def test_no_key_for_06s_stops():
    _, fake = drive(lambda t: "w" if t < 1 else "" if t < 3 else "q")
    assert fake.value_at(1.5) > 0
    assert fake.value_at(1.7) == 0


def test_eof_stops_and_closes():
    motor, _ = drive(hold("w", 1, then=None))
    assert motor.closed


def test_q_stops_and_exits():
    motor, fake = drive(hold("w", 1))
    assert motor.closed
    assert fake.t < 1.1


def test_exception_stops_motor_and_releases_pins():
    def boom(t):
        if t >= 1:
            raise RuntimeError("boom")
        return "w"

    motor = make_motor()
    fake = Fake(motor, boom)
    with pytest.raises(RuntimeError):
        run(motor, fake.keys, fake.now, fake.sleep)
    assert motor.closed
    make_motor().close()  # pins free again
