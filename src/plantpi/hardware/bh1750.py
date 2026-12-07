"""BH1750 light sensor on the I2C bus."""

import time
from collections.abc import Callable

from plantpi.hardware.errors import SensorError
from plantpi.hardware.i2c import I2cBus

ONE_TIME_HIGH_RES = 0x20  # "measure once at 1 lux resolution, then sleep"
MEASURE_SECONDS = 0.18  # datasheet: a measurement takes at most 180 ms
COUNTS_PER_LUX = 1.2  # datasheet: raw value / 1.2 = lux


class Bh1750:
    """Light level in lux."""

    def __init__(
        self,
        bus: I2cBus,
        address: int,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._bus = bus
        self._address = address
        self._sleep = sleep

    def read_lux(self) -> float:
        try:
            self._bus.write_byte(self._address, ONE_TIME_HIGH_RES)
            self._sleep(MEASURE_SECONDS)
            high, low = self._bus.read_bytes(self._address, 2)
        except OSError as e:
            raise SensorError(f"BH1750 at 0x{self._address:02x} did not respond: {e}") from e
        return ((high << 8) | low) / COUNTS_PER_LUX
