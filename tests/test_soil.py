"""Tests for the soil moisture sensor."""

import pytest

from plantpi.hardware.soil import raw_to_percent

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
