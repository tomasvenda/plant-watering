"""Tests for the float switch, using a fake switch instead of a real GPIO pin."""

import pytest

from plantpi.config import TankConfig
from plantpi.hardware.float_switch import FloatSwitch


class FakeSwitch:
    def __init__(self, is_pressed: bool) -> None:
        self.is_pressed = is_pressed

    def close(self) -> None:
        pass


@pytest.mark.parametrize(
    ("closed", "closed_means_water", "expected"),
    [
        (True, True, True),  # our wiring: closed = water present
        (False, True, False),  # our wiring: open = empty (also what a loose wire looks like)
        (True, False, False),  # float mounted the other way up
        (False, False, True),
    ],
)
def test_has_water(closed: bool, closed_means_water: bool, expected: bool) -> None:
    config = TankConfig(float_gpio=22, closed_means_water=closed_means_water)
    assert FloatSwitch(FakeSwitch(closed), config).has_water() is expected


def test_follows_the_switch_when_it_changes() -> None:
    switch = FakeSwitch(True)
    tank = FloatSwitch(switch, TankConfig(float_gpio=22, closed_means_water=True))
    assert tank.has_water() is True
    switch.is_pressed = False  # water level drops below the float
    assert tank.has_water() is False
