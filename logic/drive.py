"""Keyboard drive: hold W = forward, S = backward, Q = quit. Run: uv run python -m logic.drive"""
import os
import select
import signal
import sys
import termios
import time
import tty
from collections.abc import Callable
from types import FrameType

from gpiozero import Motor

MAX_SPEED: float = 0.8      # 80 % of full speed
RAMP_TIME: float = 1.0      # seconds from 0 to MAX_SPEED
RELEASE_TIME: float = 0.6   # seconds without a key before the motor stops
LOOP_PERIOD: float = 0.02   # seconds per loop (50 Hz)

FORWARD: int = 1
BACKWARD: int = -1
STOPPED: int = 0


def speed(direction: int, held_time: float) -> float:
    """Motor value for a direction held for held_time seconds.

    Ramps linearly from 0 to MAX_SPEED over RAMP_TIME, then stays at MAX_SPEED.

    Args:
        direction: FORWARD (+1) or BACKWARD (-1).
        held_time: Seconds since the ramp started. 0 or more.

    Returns:
        Motor value in -MAX_SPEED..MAX_SPEED; negative means backward.
    """
    return direction * MAX_SPEED * min(1, held_time / RAMP_TIME)


def run(
    motor: Motor,
    read_keys: Callable[[], str | None],
    now: Callable[[], float],
    sleep: Callable[[float], None],
) -> None:
    """Drive the motor from key presses until Q, end of input or an error.

    Each loop reads the pending keys, picks a direction (S wins over W) and sets the motor speed.
    No key for RELEASE_TIME seconds stops the motor; a new direction restarts the ramp.

    The motor is always closed on exit, so the pins are free again. Clock and keys are passed in
    so tests can fake them.

    Args:
        motor: Motor to drive. Closed when this function returns.
        read_keys: Returns the keys typed since the last call: "" if none, None if input closed.
        now: Returns the current time in seconds.
        sleep: Waits the given number of seconds.

    Raises:
        Exception: Any error from read_keys, now or sleep is passed on after the motor stops.
    """
    try:
        direction: int = STOPPED
        ramp_start: float = 0.0
        last_key_time: float = -1e9  # long ago, so the motor starts stopped
        while True:
            keys: str | None = read_keys()
            if keys is None or "q" in keys:
                return
            time_now: float = now()

            new_direction: int
            if "s" in keys:
                new_direction = BACKWARD
            elif "w" in keys:
                new_direction = FORWARD
            else:
                new_direction = direction

            if keys:
                if new_direction != direction:
                    ramp_start = time_now  # new direction starts the ramp from 0
                direction = new_direction
                last_key_time = time_now

            # Terminals never report key release; held keys repeat, so silence means released.
            if time_now - last_key_time > RELEASE_TIME:
                direction = STOPPED

            if direction == STOPPED:
                motor.value = 0
            else:
                motor.value = speed(direction, time_now - ramp_start)
            sleep(LOOP_PERIOD)
    finally:
        motor.close()  # always stop the motor and free the pins


def read_keys(input_fd: int) -> str | None:
    """Return the keys typed so far without waiting.

    Args:
        input_fd: File descriptor to read from (the terminal).

    Returns:
        The keys in lower case, "" if none are waiting, or None if the input is closed (EOF).
    """
    ready: list[int] = select.select([input_fd], [], [], 0)[0]
    if not ready:
        return ""
    raw_bytes: bytes = os.read(input_fd, 64)
    if not raw_bytes:
        return None
    return raw_bytes.decode(errors="ignore").lower()


def exit_on_signal(signal_number: int, frame: FrameType | None) -> None:
    """Signal handler: exit the program so every `finally` block still runs.

    Raises:
        SystemExit: Always.
    """
    sys.exit(0)


def main() -> None:
    """Set up the terminal and motor, then run the drive loop.

    The terminal settings are restored on exit, also after an error.
    """
    from parts.motor.actuator import make_motor

    signal.signal(signal.SIGHUP, exit_on_signal)   # SSH drop
    signal.signal(signal.SIGTERM, exit_on_signal)  # kill / systemd stop
    input_fd: int = sys.stdin.fileno()
    saved_terminal: list | None = termios.tcgetattr(input_fd) if os.isatty(input_fd) else None
    if saved_terminal:
        tty.setcbreak(input_fd)  # keys arrive at once; Ctrl+C still raises KeyboardInterrupt
    print("Hold W = forward, S = backward, Q = quit")
    try:
        run(make_motor(), lambda: read_keys(input_fd), time.monotonic, time.sleep)
    except KeyboardInterrupt:
        pass
    finally:
        if saved_terminal:
            termios.tcsetattr(input_fd, termios.TCSADRAIN, saved_terminal)  # restore normal typing


if __name__ == "__main__":
    main()
