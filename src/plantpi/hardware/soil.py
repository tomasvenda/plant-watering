"""Capacitive soil moisture sensor, read through the MCP3208."""

import statistics
import time
from collections.abc import Callable
from typing import Protocol

from plantpi.config import SoilConfig
from plantpi.hardware.errors import SensorError

ADC_MAX = 4095  # highest value a 12-bit ADC can give
PAUSE_BETWEEN_SAMPLES = 0.01  # seconds


class Adc(Protocol):
    """Anything that gives a raw reading for a channel: the Mcp3208, or a fake in tests."""

    def read_raw(self, channel: int) -> int: ...


def raw_to_percent(raw: float, raw_dry: int, raw_wet: int) -> float:
    """Convert a raw ADC reading to soil moisture: 0 % = dry, 100 % = wet.

    This sensor reads *lower* when the soil is wetter, so raw_dry > raw_wet
    (config.py guarantees that). Readings beyond the calibration points are
    clamped, so the result is always between 0 and 100.
    """
    percent = (raw_dry - raw) / (raw_dry - raw_wet) * 100
    return max(0.0, min(100.0, percent))


class SoilSensor:
    """One soil probe on one ADC channel, calibrated from config.toml."""

    def __init__(
        self,
        adc: Adc,
        config: SoilConfig,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._adc = adc
        self._config = config
        self._sleep = sleep

    def read_raw(self) -> float:
        """Take several readings and return the median (the middle value)."""
        values = []
        for _ in range(self._config.samples):
            values.append(self._adc.read_raw(self._config.adc_channel))
            self._sleep(PAUSE_BETWEEN_SAMPLES)
        raw = statistics.median(values)
        # The very ends of the range mean a wire problem, not a real soil value.
        if raw <= 0 or raw >= ADC_MAX:
            raise SensorError(f"soil sensor reads {raw}: check the wiring")
        return raw

    def read_percent(self) -> float:
        """Soil moisture in percent: 0 = dry, 100 = wet."""
        return raw_to_percent(self.read_raw(), self._config.raw_dry, self._config.raw_wet)
