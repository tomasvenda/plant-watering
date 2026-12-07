"""Tests for plantpi.config: good files load, bad files are rejected clearly."""

from pathlib import Path

import pytest

from plantpi.config import ConfigError, load_config

VALID = """\
[spi]
bus = 0
device = 0
max_speed_hz = 1_000_000

[soil]
adc_channel = 0
raw_dry = 2888
raw_wet = 1970
samples = 10

[tank]
float_gpio = 22
closed_means_water = true

[i2c]
bus = 1
bme280_address = 0x76
bh1750_address = 0x23
"""


def write_config(tmp_path: Path, text: str) -> Path:
    """Write text to a temporary config.toml and return its path."""
    path = tmp_path / "config.toml"
    path.write_text(text)
    return path


def test_valid_config_loads(tmp_path: Path) -> None:
    config = load_config(write_config(tmp_path, VALID))
    assert config.soil.raw_dry == 2888
    assert config.soil.raw_wet == 1970
    assert config.spi.max_speed_hz == 1_000_000
    assert config.tank.float_gpio == 22
    assert config.tank.closed_means_water is True
    assert config.i2c.bme280_address == 0x76


def test_real_config_file_is_valid() -> None:
    repo_root = Path(__file__).parent.parent
    load_config(repo_root / "config.toml")


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("raw_dry = 2888", 'raw_dry = "2888"', "must be a whole number"),
        ("raw_dry = 2888", "raw_dry = 1000", "raw_dry must be greater than raw_wet"),
        ("adc_channel = 0", "adc_channel = 9", "must be between 0 and 7"),
        ("samples = 10", "samples = true", "must be a whole number"),
        ("samples = 10\n", "", "missing 'samples'"),
        ("[soil]", "[soyl]", r"no \[soil\] section"),
        ("float_gpio = 22", "float_gpio = 40", "must be between 2 and 27"),
        ("closed_means_water = true", 'closed_means_water = "yes"', "must be true or false"),
        ("bh1750_address = 0x23", "bh1750_address = 0x80", "must be between 8 and 119"),
        ("bh1750_address = 0x23", "bh1750_address = 0x76", "cannot have the same address"),
    ],
)
def test_bad_values_are_rejected(tmp_path: Path, old: str, new: str, message: str) -> None:
    bad = VALID.replace(old, new)
    assert bad != VALID, "the replacement didn't change anything: check 'old'"
    with pytest.raises(ConfigError, match=message):
        load_config(write_config(tmp_path, bad))


def test_missing_file_is_reported(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "nope.toml")


def test_broken_toml_is_reported(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not valid TOML"):
        load_config(write_config(tmp_path, "[soil\n"))
