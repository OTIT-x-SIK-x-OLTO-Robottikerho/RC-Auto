"""Keyboard drive: hold W = forward, S = backward, Q = quit. Run: uv run python -m logic.drive"""
import os
import select
import signal
import sys
import termios
import time
import tty

MAX_SPEED = 0.8      # 80 % of full speed
RAMP_TIME = 1.0      # seconds from 0 to MAX_SPEED
RELEASE_TIME = 0.6   # seconds without a key before the motor stops
LOOP_PERIOD = 0.02   # seconds per loop (50 Hz)

FORWARD, BACKWARD, STOPPED = 1, -1, 0


def speed(direction, held_time):
    """Motor value for a direction (+1/-1) held for held_time seconds."""
    return direction * MAX_SPEED * min(1, held_time / RAMP_TIME)


def run(motor, read_keys, now, sleep):
    """Drive loop. read_keys() returns pending keys ("" = none, None = input closed)."""
    try:
        direction = STOPPED
        ramp_start = 0
        last_key_time = -1e9
        while True:
            keys = read_keys()
            if keys is None or "q" in keys:
                return
            time_now = now()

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


def read_keys(fd):
    """Return the keys typed so far without waiting ("" = none, None = input closed)."""
    ready, _, _ = select.select([fd], [], [], 0)
    if not ready:
        return ""
    data = os.read(fd, 64)
    if not data:
        return None
    return data.decode(errors="ignore").lower()


def main():
    """Set up the terminal and motor, then run the drive loop."""
    from parts.motor.actuator import make_motor

    signal.signal(signal.SIGHUP, lambda *_: sys.exit(0))  # SSH drop -> finally still runs
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd) if os.isatty(fd) else None
    if old_settings:
        tty.setcbreak(fd)  # keys arrive at once; Ctrl+C still raises KeyboardInterrupt
    print("Hold W = forward, S = backward, Q = quit")
    try:
        run(make_motor(), lambda: read_keys(fd), time.monotonic, time.sleep)
    except KeyboardInterrupt:
        pass
    finally:
        if old_settings:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)  # restore normal typing


if __name__ == "__main__":
    main()
