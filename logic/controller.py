"""Game controller input: analog stick, R2/L2 triggers and buttons as drive values. Used by logic/drive.py."""
import math
import sys
from types import ModuleType
from typing import Any, NamedTuple

from logic import config


class DriveInput(NamedTuple):
    """What one input source asks of the car this tick.

    Attributes:
        throttle (float): -1..1, negative = backward.
        steer (float): -1..1, negative = left.
        keys (set[str]): Key names of the held emergency-stop and quit roles.
        active (bool): True if anything at all is held (also keys that give no throttle or steer).
    """

    throttle: float
    steer: float
    keys: set[str]
    active: bool


def shape_stick(value: float) -> float:
    """Return the stick position with the deadzone removed and the curve applied, -1..1.

    Inside config.controller_deadzone it is 0; the deadzone edge gives 0 and a full push gives 1.

    Args:
        value: Raw axis position, -1..1.

    Returns:
        The shaped position, -1..1; 0 inside the deadzone.
    """
    size: float = abs(value)
    if size <= config.controller_deadzone:
        return 0.0
    scaled: float = min(1.0, (size - config.controller_deadzone) / (1 - config.controller_deadzone))
    return math.copysign(scaled ** config.controller_curve_exponent, value)


def read_trigger(joystick: Any, axis: int) -> float:
    """Return how far a trigger is pressed, 0..1, from its rest value to fully pressed (1)."""
    pressed: float = (joystick.get_axis(axis) - config.controller_trigger_rest) / (1 - config.controller_trigger_rest)
    return min(1.0, max(0.0, pressed))


def read_pad(joystick: Any) -> DriveInput:
    """Return what the controller asks for right now.

    The stick gives throttle and steer only while R2 is held; L2 scales them down, fully pressed
    gives 0. The emergency-stop and quit buttons count with or without R2 and are given as their
    keyboard key names (config.keys).

    Args:
        joystick: An open pygame Joystick, or a stand-in in tests.

    Returns:
        The input; all zero and not active if nothing is pushed or pressed.

    Raises:
        pygame.error: A configured axis or button does not exist on this controller.
    """
    throttle: float = shape_stick(joystick.get_axis(config.controller_throttle_axis))
    if config.controller_throttle_up_is_negative:
        throttle = -throttle
    steer: float = shape_stick(joystick.get_axis(config.controller_steer_axis))
    if config.controller_steer_right_is_negative:
        steer = -steer
    drive_held: bool = read_trigger(joystick, config.controller_drive_axis) > config.controller_trigger_threshold
    slow_down: float = 1 - read_trigger(joystick, config.controller_brake_axis)
    keys: set[str] = set()
    for role, button in config.controller_buttons.items():
        if joystick.get_button(button):
            keys.add(config.keys[role])
    active: bool = drive_held or throttle != 0 or steer != 0 or bool(keys)
    if not drive_held:
        return DriveInput(0.0, 0.0, keys, active)
    return DriveInput(throttle * slow_down, steer * slow_down, keys, active)


NO_INPUT: DriveInput = DriveInput(0.0, 0.0, set(), False)


class Controller:
    """One game controller that can be unplugged and plugged in again while the car runs.

    Call read() once per loop tick. It checks the connection every time and never uses the last
    values of a lost controller. After it (re)connects, its inputs are ignored until all of them
    (stick, R2 and buttons) are released once, so a stuck stick cannot jump-start the car. Messages go to stderr once per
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

    def read(self, events: list[Any]) -> DriveInput:
        """Check the connection, then return what the controller asks for.

        Uses both the plug events and the controller count, because an event can be missed.

        Args:
            events: This tick's pygame events (from the one pygame.event.get() call); others are ignored.

        Returns:
            The controller input; all zero and not active if none is connected or it is not armed yet.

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
            return NO_INPUT
        pad: DriveInput = read_pad(self.joystick)
        if not self.armed:
            self.armed = not pad.active
            return NO_INPUT
        return pad
