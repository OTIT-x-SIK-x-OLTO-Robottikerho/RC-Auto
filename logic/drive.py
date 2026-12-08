"""Keyboard drive: hold W = forward, S = backward, Q = quit. Run on the Pi over SSH."""
import os
import select
import signal
import sys
import termios
import time
import tty

MAX, RAMP, RELEASE, PERIOD = 0.8, 1.0, 0.6, 0.02  # 80 %, 1 s ramp, 0.6 s release, 50 Hz


def speed(direction, held):
    return direction * MAX * min(1, held / RAMP)


def run(motor, keys, now, sleep):
    """keys() returns pending keys ("" = none, None = EOF)."""
    try:
        d, start, last = 0, 0, -1e9
        while True:
            k = keys()
            if k is None or "q" in k:
                return
            t = now()
            nd = -1 if "s" in k else 1 if "w" in k else d
            if k and nd != d:
                start = t  # direction change (or start) restarts the ramp
            if k:
                d, last = nd, t
            if t - last > RELEASE:  # terminals never report key release; repeats stop instead
                d = 0
            motor.value = speed(d, t - start) if d else 0
            sleep(PERIOD)
    finally:
        motor.close()


def read_keys(fd):
    if not select.select([fd], [], [], 0)[0]:
        return ""
    data = os.read(fd, 64)
    return data.decode(errors="ignore").lower() if data else None


def main():
    from parts.motor.actuator import make_motor

    signal.signal(signal.SIGHUP, lambda *_: sys.exit(0))  # SSH drop -> finally still runs
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd) if os.isatty(fd) else None
    if old:
        tty.setcbreak(fd)  # keys arrive at once; Ctrl+C still raises KeyboardInterrupt
    print("Hold W = forward, S = backward, Q = quit")
    try:
        run(make_motor(), lambda: read_keys(fd), time.monotonic, time.sleep)
    except KeyboardInterrupt:
        pass
    finally:
        if old:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


if __name__ == "__main__":
    main()
