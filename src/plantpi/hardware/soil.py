"""Capacitive soil moisture sensor, read through the MCP3208."""


def raw_to_percent(raw: float, raw_dry: int, raw_wet: int) -> float:
    """Convert a raw ADC reading to soil moisture: 0 % = dry, 100 % = wet.

    This sensor reads *lower* when the soil is wetter, so raw_dry > raw_wet
    (config.py guarantees that). Readings beyond the calibration points are
    clamped, so the result is always between 0 and 100.
    """
    percent = (raw_dry - raw) / (raw_dry - raw_wet) * 100
    return max(0.0, min(100.0, percent))
