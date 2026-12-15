"""Tests for one side's ramp and brake with a fake clock. Run: uv run pytest -q tests/test_side.py"""
import pytest

from logic import config
from logic.side import Side
from parts.motor.actuator import make_motor


def make_side() -> Side:
    """Return a stopped left side, started at time 0."""
    return Side(make_motor("left", False, config.pwm_frequency), 0.0)


def hold(side: Side, value: float, start: float, end: float) -> float:
    """Update the side with value every loop period from start until end.

    Returns:
        The time of the last update.
    """
    time: float = start
    while time < end - 1e-9:
        side.update(value, time)
        time += config.loop_period
    return time - config.loop_period


def test_ramp_up_and_cap() -> None:
    """Full value reaches about 20 % after 0.5 s and stays at 40 % after 1 s."""
    side: Side = make_side()
    hold(side, 1, 0, 0.52)
    assert side.motor.value == pytest.approx(0.2, abs=0.01)
    hold(side, 1, 0.52, 2)
    assert side.motor.value == pytest.approx(0.4)


def test_changed_max_speed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Max speed 50 % gives 50 % after 2 s."""
    monkeypatch.setattr(config, "max_speed", 0.5)
    side: Side = make_side()
    hold(side, 1, 0, 2)
    assert side.motor.value == pytest.approx(0.5)


def test_lower_target_reached_sooner() -> None:
    """Half value reaches its 20 % target after 0.5 s and stays there."""
    side: Side = make_side()
    hold(side, 0.5, 0, 0.52)
    assert side.motor.value == pytest.approx(0.2)
    hold(side, 0.5, 0.52, 1)
    assert side.motor.value == pytest.approx(0.2)


def test_lower_target_applies_at_once() -> None:
    """Dropping from full to a third of the value lowers the speed in one tick."""
    side: Side = make_side()
    last: float = hold(side, 1, 0, 2)
    side.update(1 / 3, last + config.loop_period)
    assert side.motor.value == pytest.approx(0.4 / 3)


def test_zero_stops_at_once_and_restarts_ramp() -> None:
    """Value 0 (release or emergency stop) brakes at once; driving again ramps from 0."""
    side: Side = make_side()
    last: float = hold(side, 1, 0, 2)
    side.update(0, last + config.loop_period)
    assert side.motor.value == 0
    side.update(1, last + 2 * config.loop_period)
    assert 0 < side.motor.value < 0.05


def test_direction_change_brakes_then_ramps() -> None:
    """Forward to backward brakes for brake_time, then ramps up from 0 backward."""
    side: Side = make_side()
    hold(side, 1, 0, 1)
    hold(side, -1, 1, 1.1)
    assert side.motor.value == 0
    hold(side, -1, 1.1, 1.3)
    assert -0.1 < side.motor.value < 0


def test_longer_brake_time(monkeypatch: pytest.MonkeyPatch) -> None:
    """A longer brake time keeps the side braked longer."""
    monkeypatch.setattr(config, "brake_time", 0.3)
    side: Side = make_side()
    hold(side, 1, 0, 1)
    hold(side, -1, 1, 1.25)
    assert side.motor.value == 0


def test_tap_forward_then_backward() -> None:
    """Brake time counts from the last forward spin, even with a short release in between."""
    side: Side = make_side()
    hold(side, 1, 0, 0.2)         # spins forward until it is braked at 0.2
    hold(side, 0, 0.2, 0.25)      # released for 0.05 s
    hold(side, -1, 0.25, 0.3)     # 0.08 s after the brake: still braked
    assert side.motor.value == 0
    hold(side, -1, 0.3, 0.4)      # 0.18 s after: ramping backward
    assert side.motor.value < 0


def test_stop_brakes_at_once() -> None:
    """stop() (used by the watchdog) brakes the side."""
    side: Side = make_side()
    hold(side, 1, 0, 1)
    side.stop(1.0)
    assert side.motor.value == 0
    assert side.speed == 0


def test_brake_counts_from_the_braking_tick(monkeypatch: pytest.MonkeyPatch) -> None:
    """The motor spins until the tick that brakes it, so the full brake time counts from there."""
    monkeypatch.setattr(config, "brake_time", 0.1)
    side: Side = make_side()
    hold(side, 1, 0, 1)
    side.update(1, 1.0)    # last forward command: the motor spins on until the next tick
    side.update(-1, 1.02)  # braked here
    side.update(-1, 1.11)  # 0.09 s of brake so far
    assert side.motor.value == 0


def test_reverse_after_short_stall_still_brakes() -> None:
    """A loop stall shorter than the watchdog left the motor spinning, so reversing still brakes."""
    side: Side = make_side()
    last: float = hold(side, 1, 0, 1)
    side.update(-1, last + 0.3)
    assert side.motor.value == 0


def test_reverse_after_watchdog_stop_still_brakes() -> None:
    """The brake counts from the watchdog stop, not from the last loop tick."""
    side: Side = make_side()
    last: float = hold(side, 1, 0, 1)
    side.stop(last + 0.5)
    side.update(-1, last + 0.55)
    assert side.motor.value == 0
