"""Held-key input from a small pygame window. Used by logic/drive.py."""
import os
from collections.abc import Sequence
from types import ModuleType
from typing import Any

from logic import config


def open_window() -> ModuleType:
    """Open the small window that takes the keyboard (it must have focus to drive) and start the controller input.

    Returns:
        The pygame module, ready for read_keys() and Controller.

    Raises:
        pygame.error: No display (run it from a desktop session on the Pi).
    """
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    # SDL drops controller input while the window is in the background, so the stick could stay
    # pushed and the emergency-stop button would do nothing; this keeps the controller live.
    os.environ["SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS"] = "1"
    import pygame  # imported here so tests and the rest of the code never need pygame or a display

    pygame.display.init()
    pygame.joystick.init()  # not started by display.init()
    pygame.display.set_mode((480, 80))
    pygame.display.set_caption(f"RC-Auto: {key_help()}")
    return pygame


def key_help() -> str:
    """Return the drive keys from config.keys as a short help text, e.g. "hold W/A/S/D, ..."."""
    keys: dict[str, str] = {role: name.upper() for role, name in config.keys.items()}
    drive_keys: str = f"{keys['forward']}/{keys['left']}/{keys['backward']}/{keys['right']}"
    return f"hold {drive_keys}, {keys['estop']} = emergency stop, {keys['quit']} = quit"


def read_keys(pygame: ModuleType, events: list[Any], key_names: list[str]) -> set[str] | None:
    """Return which of the given keys are held right now.

    Call pygame.event.get() first: it also refreshes the key state. Without keyboard focus
    (window in the background, remote desktop dropped) every key counts as released.

    Args:
        pygame: The pygame module from open_window(), or a stand-in in tests.
        events: This tick's pygame events; only the window-close event is used.
        key_names: pygame key names to look at, e.g. ["w", "space"]; other keys are ignored.

    Returns:
        The held names from key_names (empty if none or no focus), or None if the window was closed.

    Raises:
        ValueError: A name in key_names is not a pygame key name.
    """
    for event in events:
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
