"""Tests for the steering mix. Run: uv run pytest -q tests/test_mix.py"""
import pytest

from logic import config
from logic.drive import key_values, mix

THIRD: float = 1 / 3


@pytest.mark.parametrize("held, expected", [
    ({"w"}, (1, 1)),
    ({"s"}, (-1, -1)),
    ({"w", "a"}, (THIRD, 1)),          # curve left: right side 3x faster
    ({"w", "d"}, (1, THIRD)),          # curve right
    ({"s", "a"}, (-THIRD, -1)),        # rear swings left
    ({"s", "d"}, (-1, -THIRD)),        # rear swings right
    ({"a"}, (-0.5, 0.5)),              # pivot left
    ({"d"}, (0.5, -0.5)),              # pivot right
    ({"w", "s"}, (0, 0)),
    ({"w", "s", "a"}, (0, 0)),         # stops, no pivot
    ({"w", "a", "d"}, (1, 1)),         # opposing steer keys cancel
    (set(), (0, 0)),
])
def test_mix_by_key_combo(held: set[str], expected: tuple[float, float]) -> None:
    """Each key combination gives the side values from the spec (default steer gain 0.5)."""
    assert mix(*key_values(held)) == pytest.approx(expected)


def test_remapped_forward_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """With forward set to I, I drives forward and W does nothing."""
    monkeypatch.setitem(config.keys, "forward", "i")
    assert mix(*key_values({"i"})) == pytest.approx((1, 1))
    assert mix(*key_values({"w"})) == pytest.approx((0, 0))


def test_never_above_full_power(monkeypatch: pytest.MonkeyPatch) -> None:
    """Both sides are scaled down together so the larger one is 1.0 and the ratio is kept."""
    monkeypatch.setattr(config, "steer_gain", 2.0)
    assert mix(*key_values({"w", "a"})) == pytest.approx((-THIRD, 1))  # raw -1 / 3


def test_analog_values() -> None:
    """Analog throttle and steer mix with the same formula as keys."""
    assert mix(1.0, 0.2) == pytest.approx((1.1 / 1.1, 0.9 / 1.1))
    assert mix(0.0, 0.4) == pytest.approx((0.2, -0.2))
