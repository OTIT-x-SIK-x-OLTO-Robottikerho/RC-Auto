"""Tests for the game controller input with a fake pygame. Run: uv run pytest -q tests/test_controller.py"""
from types import SimpleNamespace

import pytest

from logic import config
from logic.controller import Controller, DriveInput

ADDED: int = 1541
REMOVED: int = 1542


class FakeJoystick:
    """Stand-in for a pygame Joystick: stick axes and pressed buttons set by the test.

    Attributes:
        axes (dict[int, float]): Axis number -> position -1..1; missing axes are 0.
        buttons (set[int]): Numbers of the pressed buttons.
        attached (bool): False once the controller is unplugged.
    """

    def __init__(self, axes: dict[int, float] | None = None, buttons: set[int] | None = None) -> None:
        """Make an attached controller with the given axes and buttons."""
        self.axes: dict[int, float] = axes or {}
        self.buttons: set[int] = buttons or set()
        self.attached: bool = True

    def get_axis(self, axis: int) -> float:
        """Return the axis position; triggers rest at -1 like on many pads, other axes at 0."""
        rest: float = -1.0 if axis in (config.controller_drive_axis, config.controller_brake_axis) else 0.0
        return self.axes.get(axis, rest)

    def get_button(self, button: int) -> bool:
        """Return True if the button is pressed."""
        return button in self.buttons

    def get_instance_id(self) -> int:
        """Return the id pygame gives the open controller."""
        return 0


def fake_pygame(stick: FakeJoystick | None) -> SimpleNamespace:
    """Return a stand-in for the pygame module with the given controller plugged in (None = none)."""
    return SimpleNamespace(
        JOYDEVICEADDED=ADDED,
        JOYDEVICEREMOVED=REMOVED,
        joystick=SimpleNamespace(
            get_count=lambda: 0 if stick is None or not stick.attached else 1,
            Joystick=lambda index: stick,
        ),
    )


def forward_stick() -> FakeJoystick:
    """Return a controller with the stick pushed fully forward (up is -1) and R2 held."""
    return FakeJoystick({1: -1.0, 5: 1.0})


def unplug(stick: FakeJoystick) -> list[SimpleNamespace]:
    """Mark the controller as unplugged and return the event pygame sends for it."""
    stick.attached = False
    return [SimpleNamespace(type=REMOVED, instance_id=0)]


def armed(stick: FakeJoystick) -> Controller:
    """Return a Controller on the given stick that has seen one tick with nothing held."""
    pushed: dict[int, float] = stick.axes
    pressed: set[int] = stick.buttons
    stick.axes = {}
    stick.buttons = set()
    controller: Controller = Controller(fake_pygame(stick))
    controller.read([])
    stick.axes = pushed
    stick.buttons = pressed
    return controller


def read_pad(axes: dict[int, float], buttons: set[int] | None = None) -> DriveInput:
    """Return what an armed controller with these axes and buttons gives."""
    return armed(FakeJoystick(axes, buttons)).read([])


@pytest.mark.parametrize("axes, throttle, steer", [
    ({1: -1.0, 5: 1.0}, 1.0, 0.0),              # stick forward, R2 held
    ({1: 1.0, 5: 1.0}, -1.0, 0.0),              # stick backward
    ({0: 1.0, 5: 1.0}, 0.0, 1.0),               # full right: as hard as the key
    ({1: -1.0, 0: -1.0, 5: 1.0}, 1.0, -1.0),    # forward and left
    ({1: -1.0, 0: 1.0}, 0.0, 0.0),              # no R2: no driving
    ({1: -0.1, 0: 0.1, 5: 1.0}, 0.0, 0.0),      # inside the deadzone
    ({1: -0.575, 5: 1.0}, 0.25, 0.0),           # halfway past the deadzone: 0.5 ** 2
])
def test_stick_values(axes: dict[int, float], throttle: float, steer: float) -> None:
    """The stick gives analog throttle and steer, only while R2 is held."""
    pad: DriveInput = read_pad(axes)
    assert (pad.throttle, pad.steer) == pytest.approx((throttle, steer))


@pytest.mark.parametrize("brake_axis, throttle", [(-1.0, 1.0), (0.0, 0.5), (1.0, 0.0)])
def test_brake_trigger_slows_down(brake_axis: float, throttle: float) -> None:
    """L2 released, half or fully pressed scales the stick by 1, 0.5 or 0."""
    assert read_pad({1: -1.0, 5: 1.0, 2: brake_axis}).throttle == pytest.approx(throttle)


def test_changed_deadzone(monkeypatch: pytest.MonkeyPatch) -> None:
    """With deadzone 0.3, a stick pushed forward to 0.2 counts as centred."""
    monkeypatch.setattr(config, "controller_deadzone", 0.3)
    assert read_pad({1: -0.2, 5: 1.0}).throttle == 0


@pytest.mark.parametrize("buttons, keys", [({1}, {"space"}), ({7}, {"q"}), (set(), set())])
def test_buttons_work_without_r2(buttons: set[int], keys: set[str]) -> None:
    """The emergency-stop and quit buttons give their key names, with or without R2."""
    assert read_pad({}, buttons).keys == keys


def test_active_when_anything_is_held() -> None:
    """Stick, R2 alone or a button count as held; nothing held does not."""
    assert not read_pad({}).active
    assert read_pad({5: 1.0}).active
    assert read_pad({0: 1.0}).active
    assert read_pad({}, {1}).active


def test_no_controller(capsys: pytest.CaptureFixture[str]) -> None:
    """Without a controller it says so once and holds nothing."""
    controller: Controller = Controller(fake_pygame(None))
    assert controller.read([]).throttle == 0
    assert controller.read([]).throttle == 0
    assert capsys.readouterr().err.count("no controller found") == 1


def test_drives_once_released() -> None:
    """A controller drives after one tick with nothing held."""
    assert armed(forward_stick()).read([]).throttle == 1


def test_held_at_start_is_ignored() -> None:
    """A stick held when the program starts is ignored until released."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = Controller(fake_pygame(stick))
    assert controller.read([]).throttle == 0
    stick.axes = {}
    assert controller.read([]).throttle == 0
    stick.axes = {1: -1.0, 5: 1.0}
    assert controller.read([]).throttle == 1


def test_disconnect_event(capsys: pytest.CaptureFixture[str]) -> None:
    """Unplugging while forward cancels the input and says so once over many ticks."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    assert controller.read(unplug(stick)).throttle == 0
    for _ in range(10):
        assert controller.read([]).throttle == 0
    assert capsys.readouterr().err.count("controller disconnected") == 1


def test_stale_state_ignored_without_event() -> None:
    """A missed remove event still stops: the controller count check ignores the stuck last state."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    stick.attached = False  # no event, last state still says forward
    assert controller.read([]).throttle == 0


def test_reconnect_with_stick_held(capsys: pytest.CaptureFixture[str]) -> None:
    """After a reconnect a held stick is ignored until it is released."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    controller.read(unplug(stick))
    stick.attached = True
    assert controller.read([SimpleNamespace(type=ADDED, device_index=0)]).throttle == 0
    assert controller.read([]).throttle == 0
    assert capsys.readouterr().err.count("controller reconnected") == 1
    stick.axes = {}
    assert controller.read([]).throttle == 0
    stick.axes = {1: -1.0, 5: 1.0}
    assert controller.read([]).throttle == 1


def test_reconnect_released() -> None:
    """After a reconnect with nothing held, pushing the stick drives."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    controller.read(unplug(stick))
    stick.attached = True
    stick.axes = {}
    assert controller.read([SimpleNamespace(type=ADDED, device_index=0)]).throttle == 0
    stick.axes = {1: -1.0, 5: 1.0}
    assert controller.read([]).throttle == 1


def test_reversed_steer_axis(monkeypatch: pytest.MonkeyPatch) -> None:
    """With controller_steer_right_is_negative, stick right at -1 steers right."""
    monkeypatch.setattr(config, "controller_steer_right_is_negative", True)
    assert read_pad({0: -1.0, 5: 1.0}).steer == 1.0


def test_controller_switched_off_says_so(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """With use_controller off, a plugged-in controller is not opened or reported as found."""
    monkeypatch.setattr(config, "use_controller", False)
    controller: Controller = Controller(fake_pygame(forward_stick()))
    assert not controller.connected
    err: str = capsys.readouterr().err
    assert "controller found" not in err
    assert "use_controller" in err


def test_no_controller_with_keyboard_off(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """With use_keyboard off and no controller, the message does not promise keyboard driving."""
    monkeypatch.setattr(config, "use_keyboard", False)
    Controller(fake_pygame(None))
    err: str = capsys.readouterr().err
    assert "keyboard only" not in err
    assert "plug one in" in err


def test_reconnect_with_r2_held() -> None:
    """After a reconnect with R2 held, nothing drives until R2 is released."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    controller.read(unplug(stick))
    stick.attached = True
    stick.axes = {1: 0.0, 5: 1.0}
    controller.read([SimpleNamespace(type=ADDED, device_index=0)])
    stick.axes = {1: -1.0, 5: 1.0}
    assert controller.read([]).throttle == 0
    stick.axes = {}
    controller.read([])
    stick.axes = {1: -1.0, 5: 1.0}
    assert controller.read([]).throttle == 1
