"""Load config.toml into typed, read-only settings."""

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class ConfigError(ValueError):
    """config.toml is missing a value, or a value is wrong."""


def _get_section(raw: dict[str, Any], name: str) -> dict[str, Any]:
    section = raw.get(name)
    if not isinstance(section, dict):
        raise ConfigError(f"config.toml has no [{name}] section")
    return section


def _get_int(table: dict[str, Any], section: str, key: str, *, low: int, high: int) -> int:
    if key not in table:
        raise ConfigError(f"[{section}] is missing '{key}'")
    value = table[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfigError(f"[{section}] {key} must be a whole number, got {value!r}")
    if not low <= value <= high:
        raise ConfigError(f"[{section}] {key} = {value} must be between {low} and {high}")
    return value


def _get_bool(table: dict[str, Any], section: str, key: str) -> bool:
    if key not in table:
        raise ConfigError(f"[{section}] is missing '{key}'")
    value = table[key]
    if not isinstance(value, bool):
        raise ConfigError(f"[{section}] {key} must be true or false, got {value!r}")
    return value


@dataclass(frozen=True)
class SpiConfig:
    bus: int
    device: int
    max_speed_hz: int


@dataclass(frozen=True)
class SoilConfig:
    adc_channel: int
    raw_dry: int
    raw_wet: int
    samples: int


@dataclass(frozen=True)
class TankConfig:
    float_gpio: int
    closed_means_water: bool


@dataclass(frozen=True)
class I2cConfig:
    bus: int
    bme280_address: int
    bh1750_address: int


@dataclass(frozen=True)
class Config:
    spi: SpiConfig
    i2c: I2cConfig
    soil: SoilConfig
    tank: TankConfig


def load_config(path: str | Path) -> Config:
    """Read config.toml, check every value, and return the settings."""
    config_path = Path(path)
    try:
        with config_path.open("rb") as f:
            raw = tomllib.load(f)
    except FileNotFoundError:
        raise ConfigError(f"config file not found: {config_path}") from None
    except tomllib.TOMLDecodeError as e:
        raise ConfigError(f"{config_path} is not valid TOML: {e}") from None

    spi = _get_section(raw, "spi")
    soil = _get_section(raw, "soil")
    tank = _get_section(raw, "tank")
    i2c = _get_section(raw, "i2c")
    config = Config(
        spi=SpiConfig(
            bus=_get_int(spi, "spi", "bus", low=0, high=10),
            device=_get_int(spi, "spi", "device", low=0, high=1),
            # MCP3208 at 3.3 V is only rated up to about 1 MHz
            max_speed_hz=_get_int(spi, "spi", "max_speed_hz", low=10_000, high=1_000_000),
        ),
        soil=SoilConfig(
            adc_channel=_get_int(soil, "soil", "adc_channel", low=0, high=7),  # 8 inputs
            raw_dry=_get_int(soil, "soil", "raw_dry", low=0, high=4095),  # 12-bit ADC
            raw_wet=_get_int(soil, "soil", "raw_wet", low=0, high=4095),
            samples=_get_int(soil, "soil", "samples", low=1, high=100),
        ),
        i2c=I2cConfig(
            bus=_get_int(i2c, "i2c", "bus", low=0, high=20),
            bme280_address=_get_int(i2c, "i2c", "bme280_address", low=0x08, high=0x77),
            bh1750_address=_get_int(i2c, "i2c", "bh1750_address", low=0x08, high=0x77),
        ),
        tank=TankConfig(
            float_gpio=_get_int(tank, "tank", "float_gpio", low=2, high=27),
            closed_means_water=_get_bool(tank, "tank", "closed_means_water"),
        ),
    )

    if config.soil.raw_dry <= config.soil.raw_wet:
        raise ConfigError(
            "[soil] raw_dry must be greater than raw_wet "
            "(this sensor reads lower when the soil is wetter)"
        )

    if config.i2c.bme280_address == config.i2c.bh1750_address:
        raise ConfigError("[i2c] the BME280 and BH1750 cannot have the same address")

    return config
