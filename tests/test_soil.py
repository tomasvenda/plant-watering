"""Tests for the soil moisture sensor."""

import pytest

from plantpi.config import SoilConfig
from plantpi.hardware.errors import SensorError
from plantpi.hardware.soil import SoilSensor, raw_to_percent

DRY = 2888
WET = 1970


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (DRY, 0.0),  # calibration point: in air
        (WET, 100.0),  # calibration point: in a full glass
        (2429, 50.0),  # exactly halfway between the two
        (3500, 0.0),  # drier than "dry": clamped, not negative
        (1500, 100.0),  # wetter than "wet": clamped, not above 100
    ],
)
def test_raw_to_percent(raw: float, expected: float) -> None:
    assert raw_to_percent(raw, raw_dry=DRY, raw_wet=WET) == pytest.approx(expected)


def test_wetter_soil_gives_higher_percent() -> None:
    assert raw_to_percent(2100, DRY, WET) > raw_to_percent(2700, DRY, WET)


# ---------------------------------------------------------------- SoilSensor

CONFIG = SoilConfig(adc_channel=0, raw_dry=DRY, raw_wet=WET, samples=5)


class FakeAdc:
    """Gives back the listed values in turn, and remembers which channels were asked."""

    def __init__(self, values: list[int]) -> None:
        self.values = values
        self.channels: list[int] = []

    def read_raw(self, channel: int) -> int:
        self.channels.append(channel)
        return self.values[(len(self.channels) - 1) % len(self.values)]


def no_sleep(_seconds: float) -> None:
    """Stand-in for time.sleep, so tests don't wait."""


def make_sensor(values: list[int]) -> tuple[SoilSensor, FakeAdc]:
    adc = FakeAdc(values)
    return SoilSensor(adc, CONFIG, sleep=no_sleep), adc


def test_takes_the_configured_number_of_samples_from_the_right_channel() -> None:
    sensor, adc = make_sensor([2500])
    sensor.read_raw()
    assert adc.channels == [0, 0, 0, 0, 0]


def test_median_ignores_one_wild_reading() -> None:
    sensor, _ = make_sensor([2429, 2430, 4000, 2428, 2429])
    assert sensor.read_raw() == 2429


def test_read_percent_uses_the_calibration() -> None:
    sensor, _ = make_sensor([2429])
    assert sensor.read_percent() == pytest.approx(50.0)


@pytest.mark.parametrize("stuck_value", [0, 4095])
def test_reading_stuck_at_the_end_of_the_range_is_a_wiring_error(stuck_value: int) -> None:
    sensor, _ = make_sensor([stuck_value])
    with pytest.raises(SensorError, match="check the wiring"):
        sensor.read_percent()
