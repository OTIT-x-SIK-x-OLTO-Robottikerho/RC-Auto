"""Tests for the held-key input with a fake pygame. Run: uv run pytest -q tests/test_keyboard.py"""
from collections import defaultdict
from types import SimpleNamespace

from logic.keyboard import read_keys

QUIT_EVENT: int = 256
KEY_NAMES: list[str] = ["w", "s", "a", "d", "space", "q"]


def fake_pygame(down: set[str], focused: bool = True, events: tuple[int, ...] = ()) -> SimpleNamespace:
    """Return a stand-in for the pygame module with the given keys down and events waiting.

    Key codes are the key names themselves, so no real pygame or display is needed.
    """
    pressed: defaultdict[str, bool] = defaultdict(bool, {name: True for name in down})
    return SimpleNamespace(
        QUIT=QUIT_EVENT,
        event=SimpleNamespace(get=lambda: [SimpleNamespace(type=kind) for kind in events]),
        key=SimpleNamespace(
            get_focused=lambda: focused,
            get_pressed=lambda: pressed,
            key_code=lambda name: name,
        ),
    )


def test_two_keys_held() -> None:
    """Forward and left held together are both reported."""
    assert read_keys(fake_pygame({"w", "a"}), KEY_NAMES) == {"w", "a"}


def test_nothing_held() -> None:
    """No key down gives an empty set."""
    assert read_keys(fake_pygame(set()), KEY_NAMES) == set()


def test_other_keys_ignored() -> None:
    """Keys without a role are left out."""
    assert read_keys(fake_pygame({"x", "w"}), KEY_NAMES) == {"w"}


def test_focus_lost_releases_all() -> None:
    """Without keyboard focus every key counts as released."""
    assert read_keys(fake_pygame({"w"}, focused=False), KEY_NAMES) == set()


def test_window_closed_quits() -> None:
    """Closing the window gives None, which ends the drive loop."""
    assert read_keys(fake_pygame({"w"}, events=(QUIT_EVENT,)), KEY_NAMES) is None
