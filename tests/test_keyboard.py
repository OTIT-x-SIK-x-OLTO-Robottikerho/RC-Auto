"""Tests for the held-key input with a fake pygame. Run: uv run pytest -q tests/test_keyboard.py"""
from collections import defaultdict
from types import SimpleNamespace

import pytest

from logic import config
from logic.keyboard import key_help, read_keys

QUIT_EVENT: int = 256
KEY_NAMES: list[str] = ["w", "s", "a", "d", "space", "q"]


def fake_pygame(down: set[str], focused: bool = True) -> SimpleNamespace:
    """Return a stand-in for the pygame module with the given keys down.

    Key codes are the key names themselves, so no real pygame or display is needed.
    """
    pressed: defaultdict[str, bool] = defaultdict(bool, {name: True for name in down})
    return SimpleNamespace(
        QUIT=QUIT_EVENT,
        key=SimpleNamespace(
            get_focused=lambda: focused,
            get_pressed=lambda: pressed,
            key_code=lambda name: name,
        ),
    )


def test_two_keys_held() -> None:
    """Forward and left held together are both reported."""
    assert read_keys(fake_pygame({"w", "a"}), [], KEY_NAMES) == {"w", "a"}


def test_nothing_held() -> None:
    """No key down gives an empty set."""
    assert read_keys(fake_pygame(set()), [], KEY_NAMES) == set()


def test_other_keys_ignored() -> None:
    """Keys without a role are left out."""
    assert read_keys(fake_pygame({"x", "w"}), [], KEY_NAMES) == {"w"}


def test_focus_lost_releases_all() -> None:
    """Without keyboard focus every key counts as released."""
    assert read_keys(fake_pygame({"w"}, focused=False), [], KEY_NAMES) == set()


def test_window_closed_quits() -> None:
    """Closing the window gives None, which ends the drive loop."""
    assert read_keys(fake_pygame({"w"}), [SimpleNamespace(type=QUIT_EVENT)], KEY_NAMES) is None


def test_key_help_follows_config(monkeypatch: pytest.MonkeyPatch) -> None:
    """The help text names the keys set in config, not fixed letters."""
    monkeypatch.setattr(config, "keys", {
        "forward": "up", "backward": "down", "left": "left", "right": "right", "estop": "x", "quit": "escape",
    })
    assert key_help() == "hold UP/LEFT/DOWN/RIGHT, X = emergency stop, ESCAPE = quit"
