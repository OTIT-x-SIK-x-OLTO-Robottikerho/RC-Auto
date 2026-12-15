"""Tests for the game controller input with a fake pygame. Run: uv run pytest -q tests/test_controller.py"""
from types import SimpleNamespace

import pytest

from logic import config
from logic.controller import Controller, held_roles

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
        """Return the axis position."""
        return self.axes.get(axis, 0.0)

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
    """Return a controller with the stick pushed fully forward (up is -1)."""
    return FakeJoystick({1: -1.0})


def unplug(stick: FakeJoystick) -> list[SimpleNamespace]:
    """Mark the controller as unplugged and return the event pygame sends for it."""
    stick.attached = False
    return [SimpleNamespace(type=REMOVED, instance_id=0)]


def armed(stick: FakeJoystick) -> Controller:
    """Return a Controller on the given stick that has seen one tick with nothing held."""
    pushed: dict[int, float] = stick.axes
    stick.axes = {}
    controller: Controller = Controller(fake_pygame(stick))
    controller.read([])
    stick.axes = pushed
    return controller


@pytest.mark.parametrize("axes, buttons, held", [
    ({1: -1.0}, set(), {"w"}),               # stick forward
    ({1: 1.0}, set(), {"s"}),                # stick backward
    ({1: -0.9, 0: -0.7}, set(), {"w", "a"}),  # forward and left
    ({0: 0.8}, set(), {"d"}),                # right
    ({1: -0.4, 0: 0.4}, set(), set()),       # inside the threshold
    ({}, {1}, {"space"}),                    # emergency-stop button
    ({}, {7}, {"q"}),                        # quit button
])
def test_held_roles(axes: dict[int, float], buttons: set[int], held: set[str]) -> None:
    """Stick directions and buttons map to the matching role's key name."""
    assert held_roles(FakeJoystick(axes, buttons)) == held


def test_changed_threshold(monkeypatch: pytest.MonkeyPatch) -> None:
    """With threshold 0.8, a stick pushed forward to 0.6 does not hold forward."""
    monkeypatch.setattr(config, "controller_threshold", 0.8)
    assert held_roles(FakeJoystick({1: -0.6})) == set()


def test_no_controller(capsys: pytest.CaptureFixture[str]) -> None:
    """Without a controller it says so once and holds nothing."""
    controller: Controller = Controller(fake_pygame(None))
    assert controller.read([]) == set()
    assert controller.read([]) == set()
    assert capsys.readouterr().err.count("no controller found") == 1


def test_drives_once_released() -> None:
    """A controller drives after one tick with nothing held."""
    assert armed(forward_stick()).read([]) == {"w"}


def test_held_at_start_is_ignored() -> None:
    """A stick held when the program starts is ignored until released."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = Controller(fake_pygame(stick))
    assert controller.read([]) == set()
    stick.axes = {}
    assert controller.read([]) == set()
    stick.axes = {1: -1.0}
    assert controller.read([]) == {"w"}


def test_disconnect_event(capsys: pytest.CaptureFixture[str]) -> None:
    """Unplugging while forward cancels the input and says so once over many ticks."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    assert controller.read(unplug(stick)) == set()
    for _ in range(10):
        assert controller.read([]) == set()
    assert capsys.readouterr().err.count("controller disconnected") == 1


def test_stale_state_ignored_without_event() -> None:
    """A missed remove event still stops: the controller count check ignores the stuck last state."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    stick.attached = False  # no event, last state still says forward
    assert controller.read([]) == set()


def test_reconnect_with_stick_held(capsys: pytest.CaptureFixture[str]) -> None:
    """After a reconnect a held stick is ignored until it is released."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    controller.read(unplug(stick))
    stick.attached = True
    assert controller.read([SimpleNamespace(type=ADDED, device_index=0)]) == set()
    assert controller.read([]) == set()
    assert capsys.readouterr().err.count("controller reconnected") == 1
    stick.axes = {}
    assert controller.read([]) == set()
    stick.axes = {1: -1.0}
    assert controller.read([]) == {"w"}


def test_reconnect_released() -> None:
    """After a reconnect with nothing held, pushing the stick drives."""
    stick: FakeJoystick = forward_stick()
    controller: Controller = armed(stick)
    controller.read(unplug(stick))
    stick.attached = True
    stick.axes = {}
    assert controller.read([SimpleNamespace(type=ADDED, device_index=0)]) == set()
    stick.axes = {1: -1.0}
    assert controller.read([]) == {"w"}


def test_reversed_steer_axis(monkeypatch: pytest.MonkeyPatch) -> None:
    """With controller_steer_right_is_negative, stick right at -1 steers right."""
    monkeypatch.setattr(config, "controller_steer_right_is_negative", True)
    assert held_roles(FakeJoystick({0: -1.0})) == {config.keys["right"]}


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
