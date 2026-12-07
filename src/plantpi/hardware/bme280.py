"""BME280 air sensor (temperature, humidity, pressure) on the I2C bus."""

from collections.abc import Callable
from dataclasses import dataclass

from plantpi.hardware.errors import SensorError
from plantpi.hardware.i2c import Smbus2Bus


@dataclass(frozen=True)
class AirReading:
    temperature_c: float
    humidity_percent: float
    pressure_hpa: float


# Ranges the BME280 can actually measure (datasheet). Anything outside is a bad reading.
TEMPERATURE_RANGE = (-40.0, 85.0)
HUMIDITY_RANGE = (0.0, 100.0)
PRESSURE_RANGE = (300.0, 1100.0)


class Bme280:
    """Checks every reading and turns bus problems into SensorError."""

    def __init__(self, sample: Callable[[], AirReading], address: int) -> None:
        self._sample = sample
        self._address = address

    def read(self) -> AirReading:
        try:
            reading = self._sample()
        except OSError as e:
            raise SensorError(f"BME280 at 0x{self._address:02x} did not respond: {e}") from e
        _check("temperature", reading.temperature_c, TEMPERATURE_RANGE)
        _check("humidity", reading.humidity_percent, HUMIDITY_RANGE)
        _check("pressure", reading.pressure_hpa, PRESSURE_RANGE)
        return reading


def _check(name: str, value: float, allowed: tuple[float, float]) -> None:
    low, high = allowed
    if not low <= value <= high:
        raise SensorError(f"BME280 {name} {value:.1f} is impossible (allowed {low} to {high})")


def open_bme280_sampler(bus: Smbus2Bus, address: int) -> Callable[[], AirReading]:
    """Set up the real sensor with the RPi.bme280 library. Only works on the Pi."""
    import bme280  # imported here so tests and CI never need it

    try:
        calibration = bme280.load_calibration_params(bus.smbus, address)
    except OSError as e:
        raise SensorError(f"BME280 not found at 0x{address:02x}: {e}") from e

    def sample() -> AirReading:
        data = bme280.sample(bus.smbus, address, calibration)
        return AirReading(
            temperature_c=float(data.temperature),
            humidity_percent=float(data.humidity),
            pressure_hpa=float(data.pressure),
        )

    return sample
