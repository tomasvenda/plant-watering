"""Tests for the BME280 air sensor, using fake sample functions instead of the chip."""

import pytest

from plantpi.hardware.bme280 import AirReading, Bme280
from plantpi.hardware.errors import SensorError

ADDRESS = 0x76
NORMAL = AirReading(temperature_c=21.5, humidity_percent=55.0, pressure_hpa=1013.2)


def test_good_reading_is_passed_through() -> None:
    sensor = Bme280(lambda: NORMAL, ADDRESS)
    assert sensor.read() == NORMAL


def test_bus_error_becomes_sensor_error() -> None:
    def broken() -> AirReading:
        raise OSError("no acknowledgement")

    with pytest.raises(SensorError, match="0x76 did not respond"):
        Bme280(broken, ADDRESS).read()


@pytest.mark.parametrize(
    ("reading", "message"),
    [
        (AirReading(150.0, 55.0, 1013.0), "temperature 150.0 is impossible"),
        (AirReading(21.0, 120.0, 1013.0), "humidity 120.0 is impossible"),
        (AirReading(21.0, 55.0, 0.0), "pressure 0.0 is impossible"),
    ],
)
def test_impossible_values_are_rejected(reading: AirReading, message: str) -> None:
    with pytest.raises(SensorError, match=message):
        Bme280(lambda: reading, ADDRESS).read()
