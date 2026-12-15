"""Held-key input from a small pygame window. Used by logic/drive.py."""
import os
from collections.abc import Sequence
from types import ModuleType


def open_window() -> ModuleType:
    """Open the small window that takes the keyboard; it must have focus to drive.

    Returns:
        The pygame module, ready for read_keys().

    Raises:
        pygame.error: No display (run it from a desktop session on the Pi).
    """
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    import pygame  # imported here so tests and the rest of the code never need pygame or a display

    pygame.display.init()
    pygame.display.set_mode((480, 80))
    pygame.display.set_caption("RC-Auto: hold W/A/S/D, Space = emergency stop, Q = quit")
    return pygame


def read_keys(pygame: ModuleType, key_names: list[str]) -> set[str] | None:
    """Return which of the given keys are held right now.

    Handles the waiting window events first (this also refreshes the key state). Without keyboard
    focus (window in the background, remote desktop dropped) every key counts as released.

    Args:
        pygame: The pygame module from open_window(), or a stand-in in tests.
        key_names: pygame key names to look at, e.g. ["w", "space"]; other keys are ignored.

    Returns:
        The held names from key_names (empty if none or no focus), or None if the window was closed.

    Raises:
        ValueError: A name in key_names is not a pygame key name.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return None
    if not pygame.key.get_focused():
        return set()
    pressed: Sequence[bool] = pygame.key.get_pressed()
    held: set[str] = set()
    for name in key_names:
        if pressed[pygame.key.key_code(name)]:
            held.add(name)
    return held
