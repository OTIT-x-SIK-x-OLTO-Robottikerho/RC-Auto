"""Tests for the WASD drive loop with a fake clock. Run: uv run pytest -q tests/test_drive_loop.py"""
import signal
from collections.abc import Callable
from types import SimpleNamespace

import pytest

from logic import config
from logic.controller import Controller, DriveInput
from logic.drive import exit_on_signal, key_input, read_inputs, run, stop_if_stalled, watchdog_expired
from logic.side import Side
from parts.motor.actuator import make_motor
from test_controller import FakeJoystick, unplug
from test_controller import fake_pygame as controller_pygame
from test_keyboard import KEY_NAMES
from test_keyboard import fake_pygame as keyboard_pygame

# A script says which keys are held at a given time (None = window closed).
KeyScript = Callable[[float], set[str] | DriveInput | None]


class FakeCar:
    """Fake clock and key source for run(), recording both sides' motor values at every loop.

    The clock only moves when run() calls sleep(), so tests are fast and exact.

    Attributes:
        time (float): Current fake time in seconds.
        left (Side): Left side driven by run().
        right (Side): Right side driven by run().
        script (KeyScript): Gives the keys held at a given time.
        history (list[tuple[float, float, float]]): (time, left value, right value) at every loop.
    """

    def __init__(self, script: KeyScript) -> None:
        """Make both sides at time 0 with an empty history."""
        self.time: float = 0.0
        self.left: Side = Side(make_motor("left", False, config.pwm_frequency), 0.0)
        self.right: Side = Side(make_motor("right", False, config.pwm_frequency), 0.0)
        self.script: KeyScript = script
        self.history: list[tuple[float, float, float]] = []

    def now(self) -> float:
        """Return the fake time."""
        return self.time

    def sleep(self, seconds: float) -> None:
        """Move the fake clock forward without waiting."""
        self.time += seconds

    def keys(self) -> DriveInput | None:
        """Record both motor values, then return the scripted input for now (keys become analog values)."""
        self.history.append((self.time, self.left.motor.value, self.right.motor.value))
        scripted: set[str] | DriveInput | None = self.script(self.time)
        if isinstance(scripted, set):
            return key_input(scripted)
        return scripted

    def values_at(self, time: float) -> tuple[float, float]:
        """Return the first recorded (left, right) values at or after the given time.

        Raises:
            StopIteration: Nothing was recorded at or after that time.
        """
        record: tuple[float, float, float] = next(r for r in self.history if r[0] >= time)
        return record[1], record[2]


def drive(script: KeyScript) -> FakeCar:
    """Run the drive loop on two new sides with the given key script.

    Returns:
        The fake with its (now closed) sides and history.
    """
    fake: FakeCar = FakeCar(script)
    run(fake.left, fake.right, fake.keys, fake.now, fake.sleep)
    return fake


def steps(*parts: tuple[float, set[str]]) -> KeyScript:
    """Return a script holding each key set until its end time, then pressing Q.

    Args:
        parts: (end time, held keys) in time order.
    """
    def script(time: float) -> set[str]:
        """Return the keys held at this time."""
        for end, held in parts:
            if time < end:
                return held
        return {"q"}
    return script


def test_hold_forward() -> None:
    """Forward ramps both sides to about 20 % in 0.5 s and 40 % in 2 s."""
    fake: FakeCar = drive(steps((3, {"w"})))
    assert fake.values_at(0.52) == pytest.approx((0.2, 0.2), abs=0.02)
    assert fake.values_at(2) == pytest.approx((0.4, 0.4))


def test_hold_backward() -> None:
    """Backward drives both sides backward."""
    fake: FakeCar = drive(steps((3, {"s"})))
    assert fake.values_at(2) == pytest.approx((-0.4, -0.4))


def test_forward_and_left_curves_left() -> None:
    """Forward + left: right side 3x faster than left."""
    fake: FakeCar = drive(steps((3, {"w", "a"})))
    assert fake.values_at(2) == pytest.approx((0.4 / 3, 0.4))


def test_release_stops_within_one_loop() -> None:
    """Releasing the last key stops both sides by the next loop."""
    fake: FakeCar = drive(steps((1, {"w"}), (2, set())))
    assert fake.values_at(0.9)[0] > 0
    assert fake.values_at(1 + 2 * config.loop_period) == (0, 0)


@pytest.mark.parametrize("held", [{"w", "s"}, {"w", "s", "a"}])
def test_forward_and_backward_stops(held: set[str]) -> None:
    """Forward + backward (with or without a steer key) keeps the car stopped."""
    fake: FakeCar = drive(steps((1, {"w"}), (2, held)))
    assert fake.values_at(1.5) == (0, 0)


def test_estop_latches_until_all_released() -> None:
    """Emergency stop holds even with forward still held; after full release, forward ramps again."""
    fake: FakeCar = drive(steps((1, {"w"}), (1.5, {"w", "space"}), (2, {"w"}), (2.2, set()), (4, {"w"})))
    assert fake.values_at(1.1) == (0, 0)
    assert fake.values_at(1.9) == (0, 0)
    assert fake.values_at(2.72) == pytest.approx((0.2, 0.2), abs=0.02)


def test_quit_during_estop() -> None:
    """Q exits even while the emergency stop is latched."""
    fake: FakeCar = drive(steps((1, {"space"}), (5, {"space", "q"})))
    assert fake.time < 1.1
    assert fake.left.motor.closed and fake.right.motor.closed


def test_quit_key_stops_and_exits() -> None:
    """Q stops both sides and frees the pins at once."""
    fake: FakeCar = drive(steps((1, {"w"})))
    assert fake.time < 1.1
    assert fake.left.motor.closed and fake.right.motor.closed


def test_window_closed_stops_and_exits() -> None:
    """A closed window (None from the input) stops both sides and exits."""
    fake: FakeCar = drive(lambda time: {"w"} if time < 1 else None)
    assert fake.left.motor.closed and fake.right.motor.closed


def test_crash_stops_both_sides() -> None:
    """An error in the loop still stops both sides and frees the pins."""
    def crash_after_1s(time: float) -> set[str]:
        """Hold forward, then raise an error after 1 s."""
        if time >= 1:
            raise RuntimeError("boom")
        return {"w"}

    fake: FakeCar = FakeCar(crash_after_1s)
    with pytest.raises(RuntimeError):
        run(fake.left, fake.right, fake.keys, fake.now, fake.sleep)
    assert fake.left.motor.closed and fake.right.motor.closed


def test_sigterm_exits() -> None:
    """SIGTERM raises SystemExit, so the loop's finally stops both sides."""
    with pytest.raises(SystemExit):
        exit_on_signal(signal.SIGTERM, None)


@pytest.mark.parametrize("now, expected", [(0.4, False), (0.6, True)])
def test_watchdog_expired(now: float, expected: bool) -> None:
    """A tick older than the watchdog time (0.5 s) has expired."""
    assert watchdog_expired(0.0, now, config.watchdog_time) is expected


def test_watchdog_keeps_fresh_loop_driving() -> None:
    """A loop that ticked recently keeps driving."""
    fake: FakeCar = FakeCar(steps())
    fake.left.update(1, 0.0)
    fake.left.update(1, config.loop_period)
    stop_if_stalled([fake.left, fake.right], 0.3)
    assert fake.left.motor.value > 0


def test_watchdog_stops_stalled_loop() -> None:
    """A loop stuck for longer than the watchdog time gets both sides stopped."""
    fake: FakeCar = FakeCar(steps())
    fake.left.update(1, 0.0)
    fake.left.update(1, config.loop_period)
    stop_if_stalled([fake.left, fake.right], 0.6)
    assert fake.left.motor.value == 0


def drive_with_controller(keys: KeyScript, stick: FakeJoystick | None,
                          stick_axes: Callable[[float], dict[int, float]], unplug_at: float) -> FakeCar:
    """Run the drive loop on keyboard and controller input together.

    Args:
        keys: Keys held on the keyboard at a given time (Q at the end quits).
        stick: The controller, or None for no controller.
        stick_axes: Stick axis positions at a given time.
        unplug_at: Time the controller is unplugged.

    Returns:
        The fake with its (now closed) sides and history.
    """
    controller: Controller = Controller(controller_pygame(stick))

    def script(time: float) -> DriveInput | None:
        """Move the stick, unplug it when due, and read both inputs as main() does."""
        events: list[SimpleNamespace] = []
        if stick is not None:
            stick.axes = stick_axes(time)
            if time >= unplug_at and stick.attached:
                events = unplug(stick)
        pygame: SimpleNamespace = keyboard_pygame(keys(time))
        pygame.event = SimpleNamespace(get=lambda: events)
        return read_inputs(pygame, controller, KEY_NAMES)

    return drive(script)


def stick_forward_left(time: float) -> dict[int, float]:
    """Released for the first 0.1 s (to arm the controller), then R2 fully pressed and the stick left."""
    return {} if time < 0.1 else {0: -1.0, 5: 1.0}


def test_controller_disconnect_stops_within_one_loop() -> None:
    """Unplugging the controller while it drives stops both sides by the next loop."""
    fake: FakeCar = drive_with_controller(steps((3, set())), FakeJoystick(), stick_forward_left, 1)
    assert fake.values_at(0.9)[1] > 0
    assert fake.values_at(1 + 2 * config.loop_period) == (0, 0)
    assert fake.values_at(2) == (0, 0)


def test_disconnect_while_driving_stops_even_with_a_key_held() -> None:
    """Key forward + R2 + stick left; unplugging while R2 is pressed is an emergency stop, the key cannot drive on."""
    fake: FakeCar = drive_with_controller(steps((3, {"w"})), FakeJoystick(), stick_forward_left, 1.5)
    assert fake.values_at(1.4) == pytest.approx((0.4 / 3, 0.4))
    assert fake.values_at(1.5 + 2 * config.loop_period) == (0, 0)
    assert fake.values_at(2.9) == (0, 0)


def test_keyboard_keeps_driving_when_idle_controller_disconnects() -> None:
    """With no pedal pressed, unplugging the controller does not stop the key."""
    fake: FakeCar = drive_with_controller(steps((3, {"w"})), FakeJoystick(), lambda time: {}, 1.5)
    assert fake.values_at(2.9) == pytest.approx((0.4, 0.4))


def test_keyboard_works_without_controller() -> None:
    """With no controller the keyboard drives the car."""
    fake: FakeCar = drive_with_controller(steps((3, {"w"})), None, stick_forward_left, 99)
    assert fake.values_at(2) == pytest.approx((0.4, 0.4))


def test_keyboard_off_ignores_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    """With use_keyboard off, the W key does nothing and only the stick steers (Q still quits)."""
    monkeypatch.setattr(config, "use_keyboard", False)
    fake: FakeCar = drive_with_controller(steps((3, {"w"})), FakeJoystick(), stick_forward_left, 2)
    assert fake.values_at(1.4) == pytest.approx((0.4 / 3, 0.4))
    assert fake.values_at(2.5) == (0, 0)


def test_controller_off_ignores_stick(monkeypatch: pytest.MonkeyPatch) -> None:
    """With use_controller off, the stick does nothing and only the keys drive."""
    monkeypatch.setattr(config, "use_controller", False)
    fake: FakeCar = drive_with_controller(steps((3, {"w"})), FakeJoystick(), stick_forward_left, 99)
    assert fake.values_at(2) == pytest.approx((0.4, 0.4))


def test_keyboard_off_still_stops_on_estop_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """With use_keyboard off, the emergency-stop key still stops the car the controller drives."""
    monkeypatch.setattr(config, "use_keyboard", False)
    fake: FakeCar = drive_with_controller(steps((1, set()), (3, {"space"})), FakeJoystick(), stick_forward_left, 99)
    assert fake.values_at(0.9) != (0, 0)
    assert fake.values_at(1.1) == (0, 0)


def test_keyboard_drives_without_r2() -> None:
    """The keyboard needs no pedal pressed (the controller is only armed, nothing pushed)."""
    fake: FakeCar = drive_with_controller(steps((3, {"w"})), FakeJoystick(), lambda time: {}, 99)
    assert fake.values_at(2) == pytest.approx((0.4, 0.4))


def test_small_steer_curves_a_little() -> None:
    """R2 and a little left on the stick curves less than full left."""
    def stick(time: float) -> dict[int, float]:
        """Armed first, then R2 fully pressed with the stick a bit left."""
        return {} if time < 0.1 else {0: -0.4, 5: 1.0}

    fake: FakeCar = drive_with_controller(steps((3, set())), FakeJoystick(), stick, 99)
    left: float
    right: float
    left, right = fake.values_at(2)
    assert 0.4 / 3 < left < right == pytest.approx(0.4)


def test_keyboard_and_stick_same_way_are_limited() -> None:
    """Left key plus stick left steers as hard as one of them, not more."""
    fake: FakeCar = drive_with_controller(steps((3, {"w", "a"})), FakeJoystick(), stick_forward_left, 99)
    assert fake.values_at(2) == pytest.approx((0.4 / 3, 0.4))


def test_l2_halves_the_speed() -> None:
    """L2 pressed halfway halves the speed R2 gives."""
    def stick(time: float) -> dict[int, float]:
        """Armed first, then R2 fully pressed and L2 halfway."""
        return {} if time < 0.1 else {5: 1.0, 2: 0.0}

    fake: FakeCar = drive_with_controller(steps((3, set())), FakeJoystick(), stick, 99)
    assert fake.values_at(2) == pytest.approx((0.2, 0.2))


def test_r2_released_stops() -> None:
    """Letting go of R2 with the stick still pushed stops the car."""
    def stick(time: float) -> dict[int, float]:
        """Stick left; R2 pressed until 1 s."""
        return {} if time < 0.1 else {0: -1.0, 5: 1.0 if time < 1 else -1.0}

    fake: FakeCar = drive_with_controller(steps((3, set())), FakeJoystick(), stick, 99)
    assert fake.values_at(0.9)[0] > 0
    assert fake.values_at(1 + 2 * config.loop_period) == (0, 0)


def test_l2_alone_reverses() -> None:
    """L2 alone drives backward."""
    def stick(time: float) -> dict[int, float]:
        """Armed first, then L2 fully pressed."""
        return {} if time < 0.1 else {2: 1.0}

    fake: FakeCar = drive_with_controller(steps((3, set())), FakeJoystick(), stick, 99)
    assert fake.values_at(2) == pytest.approx((-0.4, -0.4))
