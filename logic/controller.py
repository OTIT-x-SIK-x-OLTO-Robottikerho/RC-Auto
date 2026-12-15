"""Game controller input: maps the stick and buttons to the keyboard's roles. Used by logic/drive.py."""
import sys
from types import ModuleType
from typing import Any

from logic import config


def held_roles(joystick: Any) -> set[str]:
    """Return the key names of the roles the controller holds right now.

    A stick direction counts when the stick is pushed further than config.controller_threshold.
    Roles are given as their keyboard key names (config.keys), so the drive loop treats them
    like held keys.

    Args:
        joystick: An open pygame Joystick, or a stand-in in tests.

    Returns:
        The held key names; empty if nothing is pushed or pressed.

    Raises:
        pygame.error: A configured axis or button does not exist on this controller.
    """
    threshold: float = config.controller_threshold
    throttle: float = joystick.get_axis(config.controller_throttle_axis)
    if config.controller_throttle_up_is_negative:
        throttle = -throttle
    steer: float = joystick.get_axis(config.controller_steer_axis)
    if config.controller_steer_right_is_negative:
        steer = -steer
    held: set[str] = set()
    if throttle > threshold:
        held.add(config.keys["forward"])
    if throttle < -threshold:
        held.add(config.keys["backward"])
    if steer > threshold:
        held.add(config.keys["right"])
    if steer < -threshold:
        held.add(config.keys["left"])
    for role, button in config.controller_buttons.items():
        if joystick.get_button(button):
            held.add(config.keys[role])
    return held


class Controller:
    """One game controller that can be unplugged and plugged in again while the car runs.

    Call read() once per loop tick. It checks the connection every time and never uses the last
    values of a lost controller. After it (re)connects, its inputs are ignored until all of them
    are released once, so a stuck stick cannot jump-start the car. Messages go to stderr once per
    event, not every tick.

    Attributes:
        pygame (ModuleType): The pygame module, with the joystick part started.
        joystick (Any): The open pygame Joystick, or None if none was ever found.
        connected (bool): True while the controller is plugged in.
        armed (bool): True once all inputs were released after connecting.
    """

    def __init__(self, pygame: ModuleType) -> None:
        """Open the first controller, or print why there is none (one can be plugged in later).

        With use_controller off, no controller is opened.
        """
        self.pygame: ModuleType = pygame
        self.joystick: Any = None
        self.connected: bool = False
        self.armed: bool = False
        if not config.use_controller:
            print("controller switched off (use_controller = False) - keyboard only", file=sys.stderr)
        elif pygame.joystick.get_count() > 0:
            self.connect(0, "controller found - release all inputs to drive")
        elif config.use_keyboard:
            print("no controller found - keyboard only", file=sys.stderr)
        else:
            print("no controller found - plug one in to drive (use_keyboard = False)", file=sys.stderr)

    def connect(self, index: int, message: str) -> None:
        """Open the controller with the given pygame device index, unarmed, and print the message."""
        self.joystick = self.pygame.joystick.Joystick(index)
        self.connected = True
        self.armed = False
        print(message, file=sys.stderr)

    def disconnect(self) -> None:
        """Cancel all controller inputs; print the message only for the first tick of a disconnect."""
        if self.connected:
            print("controller disconnected - controller inputs cancelled", file=sys.stderr)
        self.connected = False
        self.armed = False

    def read(self, events: list[Any]) -> set[str]:
        """Check the connection, then return the key names of the roles the controller holds.

        Uses both the plug events and the controller count, because an event can be missed.

        Args:
            events: This tick's pygame events (from the one pygame.event.get() call); others are ignored.

        Returns:
            The held key names, or an empty set if no controller is connected or it is not armed yet.

        Raises:
            pygame.error: A configured axis or button does not exist on this controller.
        """
        for event in events:
            if event.type == self.pygame.JOYDEVICEREMOVED and self.connected \
                    and event.instance_id == self.joystick.get_instance_id():
                self.disconnect()
            elif event.type == self.pygame.JOYDEVICEADDED and not self.connected:
                self.connect(event.device_index, "controller reconnected - release all inputs to drive")
        # shortcut: only sees the loss of the last controller plugged in; check per device if a second pad is ever used
        if self.connected and self.pygame.joystick.get_count() == 0:
            self.disconnect()
        if not self.connected:
            return set()
        held: set[str] = held_roles(self.joystick)
        if not self.armed:
            self.armed = not held
            return set()
        return held
