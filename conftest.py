"""pytest setup: every test runs on gpiozero mock pins, so no Raspberry Pi is needed."""
from collections.abc import Iterator

import pytest
from gpiozero import Device
from gpiozero.pins.mock import MockFactory, MockPWMPin


@pytest.fixture(autouse=True)
def mock_pins() -> Iterator[MockFactory]:
    """Give each test fresh mock pins and reset them afterwards.

    Returns:
        The mock pin factory, so a test can read pin states.
    """
    # PWM pin class needed: plain mock pins can't do Motor's PWM.
    Device.pin_factory = MockFactory(pin_class=MockPWMPin)
    yield Device.pin_factory
    Device.pin_factory.reset()


@pytest.fixture(autouse=True)
def both_inputs_on(monkeypatch: pytest.MonkeyPatch) -> None:
    """Turn keyboard and controller on, so the user's settings in logic/config.py can't break tests."""
    from logic import config

    monkeypatch.setattr(config, "use_keyboard", True)
    monkeypatch.setattr(config, "use_controller", True)
