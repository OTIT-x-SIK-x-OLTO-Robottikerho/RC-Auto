"""Tests for the drive settings check. Run: uv run pytest -q tests/test_config.py"""
import pytest

from logic import config


def test_defaults_are_valid() -> None:
    """The shipped settings pass the check."""
    config.check_config()


def test_default_keys() -> None:
    """Default keys are W/S/A/D, Space and Q."""
    assert config.keys == {
        "forward": "w", "backward": "s", "left": "a", "right": "d", "estop": "space", "quit": "q",
    }


@pytest.mark.parametrize("name, value", [
    ("max_speed", 1.5),
    ("max_speed", -0.1),
    ("ramp_time", 0),
    ("ramp_time", -1),
    ("brake_time", 0.05),
    ("watchdog_time", 0),
    ("watchdog_time", -0.5),
])
def test_bad_value_is_refused(monkeypatch: pytest.MonkeyPatch, name: str, value: float) -> None:
    """An out-of-range setting stops the program with an error naming it."""
    monkeypatch.setattr(config, name, value)
    with pytest.raises(ValueError, match=name):
        config.check_config()


def test_same_key_twice_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Two roles on one key stop the program with an error naming that key."""
    monkeypatch.setitem(config.keys, "left", "W")
    with pytest.raises(ValueError, match="'w'"):
        config.check_config()
