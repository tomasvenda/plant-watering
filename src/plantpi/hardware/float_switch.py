"""Float switch in the water tank: is there enough water for the pump?"""

from typing import Protocol

from plantpi.config import TankConfig


class Switch(Protocol):
    """Anything that says whether a switch is closed: gpiozero's Button, or a fake."""

    @property
    def is_pressed(self) -> bool: ...

    def close(self) -> None: ...


class FloatSwitch:
    """Reports whether the tank has water, based on whether the float switch is closed."""

    def __init__(self, switch: Switch, config: TankConfig) -> None:
        self._switch = switch
        self._closed_means_water = config.closed_means_water

    def has_water(self) -> bool:
        closed = self._switch.is_pressed
        return closed if self._closed_means_water else not closed


def open_switch_input(config: TankConfig) -> Switch:
    """Set up the real GPIO pin. Only works on the Pi."""
    from gpiozero import Button  # imported here so tests and CI never need it

    button = Button(config.float_gpio, pull_up=True)
    switch: Switch = button
    return switch
