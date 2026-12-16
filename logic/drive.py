"""WASD drive of both sides from a pygame window. Run on the Pi desktop: uv run python -m logic.drive"""
import signal
import sys
import threading
import time
from collections.abc import Callable
from types import FrameType, ModuleType
from typing import Any

from gpiozero import GPIODeviceClosed

from logic import config
from logic.controller import Controller, DriveInput
from logic.keyboard import key_help, read_keys
from logic.side import Side


def key_values(held: set[str]) -> tuple[float, float]:
    """Turn the held keys into (throttle, steer), each -1, 0 or 1.

    Throttle is forward minus backward, steer is right minus left. Forward and backward together
    stop the car whatever the steer keys do. Keys are looked up by role in config.keys.

    Args:
        held: Names of the held keys; empty means none.

    Returns:
        (throttle, steer); both 0 if forward and backward are held together.
    """
    forward: bool = config.keys["forward"] in held
    backward: bool = config.keys["backward"] in held
    if forward and backward:
        return 0.0, 0.0
    steer: int = int(config.keys["right"] in held) - int(config.keys["left"] in held)
    return float(int(forward) - int(backward)), float(steer)


def key_input(keys: set[str]) -> DriveInput:
    """Return the keyboard's held keys as a DriveInput.

    Args:
        keys: Names of the held keys, lower case.

    Returns:
        The input; active if any key is held.
    """
    throttle: float
    steer: float
    throttle, steer = key_values(keys)
    estop: bool = config.keys["estop"] in keys
    quit: bool = config.keys["quit"] in keys
    return DriveInput(throttle, steer, estop, quit, bool(keys))


def mix(throttle: float, steer: float) -> tuple[float, float]:
    """Turn throttle and steer into (left, right) side values for differential steering.

    While reversing the steer is flipped, so the rear swings toward the pressed side.

    Args:
        throttle: -1..1, negative = backward.
        steer: -1..1, negative = left.

    Returns:
        (left, right), each -1..1 (negative = backward), scaled together so neither exceeds 1.
    """
    if throttle < 0:
        steer = -steer
    left: float = throttle + config.steer_gain * steer
    right: float = throttle - config.steer_gain * steer
    scale: float = max(1.0, abs(left), abs(right))
    return left / scale, right / scale


def watchdog_expired(last_tick: float, now: float, watchdog_time: float) -> bool:
    """Return True if the last loop tick is older than watchdog_time seconds."""
    return now - last_tick > watchdog_time


def stop_if_stalled(sides: list[Side], now: float) -> None:
    """Stop every side whose last loop tick is older than config.watchdog_time.

    Args:
        sides: The sides to check.
        now: Current time in seconds.

    Raises:
        gpiozero.GPIODeviceClosed: A stalled side's motor is already closed.
    """
    for side in sides:
        if watchdog_expired(side.last_tick, now, config.watchdog_time):
            side.stop(now)


def watch(sides: list[Side]) -> None:
    """Watchdog thread: stop the sides if the drive loop gets stuck.

    Runs as a daemon thread, so it ends with the program. It also ends early if it tries to stop
    a motor that run() has already closed.

    Args:
        sides: The sides to stop when their loop tick gets too old.
    """
    try:
        while True:
            time.sleep(config.loop_period)
            stop_if_stalled(sides, time.monotonic())
    except GPIODeviceClosed:
        return  # the program is ending and the motors are already stopped


def read_inputs(pygame: ModuleType, controller: Controller, key_names: list[str]) -> DriveInput | None:
    """Read this tick's events once and return what the keyboard and the controller ask for.

    Only the inputs switched on in config (use_keyboard, use_controller) count, except the
    keyboard emergency-stop and quit keys, which always count. Throttle and steer of the two
    sources are added and limited to -1..1.

    pygame.event.get() empties the event queue, so it is called only here and both readers get
    the same events.

    Args:
        pygame: The pygame module from open_window(), or a stand-in in tests.
        controller: The game controller input (it may have no controller connected).
        key_names: pygame key names to look at on the keyboard.

    Returns:
        The combined input, or None if the window was closed.

    Raises:
        ValueError: A name in key_names is not a pygame key name.
        pygame.error: A configured controller axis or button does not exist on the controller.
    """
    events: list[Any] = pygame.event.get()
    keys: set[str] | None = read_keys(pygame, events, key_names)
    if keys is None:
        return None  # closing the window quits even with use_keyboard off
    # The stop keys always count, so the car can be stopped from the Pi even with the keyboard off.
    stop_keys: set[str] = keys & {config.keys["estop"], config.keys["quit"]}
    combined: DriveInput = key_input(keys) if config.use_keyboard else key_input(stop_keys)
    if config.use_controller:
        pad: DriveInput = controller.read(events)
        combined = DriveInput(
            max(-1.0, min(1.0, combined.throttle + pad.throttle)),
            max(-1.0, min(1.0, combined.steer + pad.steer)),
            combined.estop or pad.estop,
            combined.quit or pad.quit,
            combined.active or pad.active,
        )
    return combined


def run(
    left: Side,
    right: Side,
    read_input: Callable[[], DriveInput | None],
    now: Callable[[], float],
    sleep: Callable[[float], None],
) -> None:
    """Drive both sides from the keyboard and controller input until quit, window close or an error.

    Each loop reads the input, mixes it into side values and updates both sides. The
    emergency-stop key latches a stop until every key is released; the quit key works even then.

    Both motors are always closed on exit, so the pins are free again. Clock and keys are
    passed in so tests can fake them.

    Args:
        left: Left side. Its motor is closed when this function returns.
        right: Right side. Its motor is closed when this function returns.
        read_input: Returns the combined keyboard and controller input, or None if the window was closed.
        now: Returns the current time in seconds.
        sleep: Waits the given number of seconds.

    Raises:
        Exception: Any error from read_input, now or sleep is passed on after both sides stop.
    """
    try:
        estop: bool = False
        while True:
            command: DriveInput | None = read_input()
            if command is None or command.quit:
                return
            if command.estop:
                estop = True
            elif not command.active:
                estop = False
            values: tuple[float, float] = (0.0, 0.0) if estop else mix(command.throttle, command.steer)
            time_now: float = now()
            left.update(values[0], time_now)
            right.update(values[1], time_now)
            sleep(config.loop_period)
    finally:
        left.motor.close()  # always stop both sides and free the pins
        right.motor.close()


def exit_on_signal(signal_number: int, frame: FrameType | None) -> None:
    """Signal handler: exit the program so every `finally` block still runs.

    Args:
        signal_number: The signal received (SIGTERM or SIGHUP); not used.
        frame: The stack frame it interrupted; not used.

    Raises:
        SystemExit: Always.
    """
    sys.exit(0)


def main() -> None:
    """Check the settings, open the input window and both sides, then run the drive loop.

    Raises:
        ValueError: A setting in logic/config.py is invalid.
        pygame.error: No display to open the window on.
    """
    from logic.keyboard import open_window
    from parts.motor.actuator import make_motor

    config.check_config()
    pygame: ModuleType = open_window()
    signal.signal(signal.SIGTERM, exit_on_signal)  # after pygame, which may set its own handler
    signal.signal(signal.SIGHUP, exit_on_signal)  # SSH connection dropped: stop instead of dying with the motors on
    start: float = time.monotonic()
    left: Side = Side(make_motor("left", config.left_inverted, config.pwm_frequency), start)
    right: Side = Side(make_motor("right", config.right_inverted, config.pwm_frequency), start)
    threading.Thread(target=watch, args=([left, right],), daemon=True).start()
    controller: Controller = Controller(pygame)
    key_names: list[str] = list(config.keys.values())
    if config.use_keyboard:
        print(f"Click the window, then {key_help()}")
    if config.use_controller:
        print("Drive with the controller")
    try:
        run(left, right, lambda: read_inputs(pygame, controller, key_names), time.monotonic, time.sleep)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
