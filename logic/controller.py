"""Game controller input: gas and brake pedals (R2/L2), steering stick and buttons as drive values. Used by logic/drive.py."""
import math
import sys
from types import ModuleType
from typing import Any, NamedTuple

from logic import config
from logic.config import AnalogInput


class DriveInput(NamedTuple):
    """What one input source asks of the car this tick.

    Attributes:
        throttle (float): -1..1, negative = backward.
        steer (float): -1..1, negative = left.
        estop (bool): True while the emergency stop is asked for.
        quit (bool): True while quitting is asked for.
        active (bool): True if anything at all is held (also inputs that give no throttle or steer).
    """

    throttle: float
    steer: float
    estop: bool
    quit: bool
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


def read_pedal(joystick: Any, pedal: AnalogInput) -> float:
    """Return how far a pedal is pressed, 0 (not pressed) to 1 (fully pressed).

    A press of config.controller_pedal_threshold or less counts as 0, so a resting axis that drifts
    a little does not drive the car.

    Args:
        joystick: An open pygame Joystick, or a stand-in in tests.
        pedal: The axis, its resting value and its fully pressed value.

    Returns:
        The press, 0..1.

    Raises:
        pygame.error: The axis does not exist on this controller.
    """
    pressed: float = (joystick.get_axis(pedal.axis) - pedal.rest) / (pedal.full - pedal.rest)
    pressed = min(1.0, max(0.0, pressed))
    if pressed <= config.controller_pedal_threshold:
        return 0.0
    return pressed


def read_pad(joystick: Any) -> DriveInput:
    """Return what the controller asks for right now.

    Throttle is gas minus brake: gas alone drives forward, brake alone reverses, both together
    cancel out. The stick only steers. With neither pedal pressed, throttle and steer are 0, so
    the car stops. The emergency-stop and quit buttons count with or without a pedal.

    Args:
        joystick: An open pygame Joystick, or a stand-in in tests.

    Returns:
        The input; all zero and not active if nothing is pushed or pressed.

    Raises:
        pygame.error: A configured axis or button does not exist on this controller.
    """
    gas: float = read_pedal(joystick, config.controller_gas)
    brake: float = read_pedal(joystick, config.controller_brake)
    steer: float = shape_stick(joystick.get_axis(config.controller_steer_axis))
    if config.controller_steer_right_is_negative:
        steer = -steer
    estop: bool = bool(joystick.get_button(config.controller_buttons["estop"]))
    quit: bool = bool(joystick.get_button(config.controller_buttons["quit"]))
    active: bool = gas > 0 or brake > 0 or steer != 0 or estop or quit
    if gas == 0 and brake == 0:
        return DriveInput(0.0, 0.0, estop, quit, active)
    return DriveInput(gas - brake, steer, estop, quit, active)


NO_INPUT: DriveInput = DriveInput(0.0, 0.0, False, False, False)


class Controller:
    """One game controller that can be unplugged and plugged in again while the car runs.

    Call read() once per loop tick. It checks the connection every time and never uses the last
    values of a lost controller. After it (re)connects, its inputs are ignored until all of them
    (stick, pedals and buttons) are released once, so a stuck stick cannot jump-start the car.
    If it is unplugged while a pedal is pressed, one emergency stop is given. Messages go to stderr
    once per event, not every tick.

    Attributes:
        pygame (ModuleType): The pygame module, with the joystick part started.
        joystick (Any): The open pygame Joystick, or None if none was ever found.
        connected (bool): True while the controller is plugged in.
        armed (bool): True once all inputs were released after connecting.
        was_driving (bool): True if a pedal was pressed on the last tick.
        stop_pending (bool): True if the controller was lost while driving and the stop is not given yet.
    """

    def __init__(self, pygame: ModuleType) -> None:
        """Open the first controller, or print why there is none (one can be plugged in later).

        With use_controller off, no controller is opened.
        """
        self.pygame: ModuleType = pygame
        self.joystick: Any = None
        self.connected: bool = False
        self.armed: bool = False
        self.was_driving: bool = False
        self.stop_pending: bool = False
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
            self.stop_pending = self.was_driving
        self.connected = False
        self.armed = False
        self.was_driving = False

    def read(self, events: list[Any]) -> DriveInput:
        """Check the connection, then return what the controller asks for.

        Uses both the plug events and the controller count, because an event can be missed.

        Args:
            events: This tick's pygame events (from the one pygame.event.get() call); others are ignored.

        Returns:
            The controller input; all zero and not active if none is connected or it is not armed yet.
            Once after a controller was lost while a pedal was pressed: an emergency stop.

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
        if self.stop_pending:
            self.stop_pending = False
            return DriveInput(0.0, 0.0, True, False, True)
        if not self.connected:
            return NO_INPUT
        pad: DriveInput = read_pad(self.joystick)
        if not self.armed:
            self.armed = not pad.active
            return NO_INPUT
        self.was_driving = pad.throttle != 0
        return pad
