"""Hardware test: soil moisture as a percentage, calibrated from config.toml."""

import time
import tomllib
from pathlib import Path

import spidev

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.toml"


def load_config(path: Path) -> dict:
    with path.open("rb") as f:
        return tomllib.load(f)


def read_adc(spi: spidev.SpiDev, channel: int) -> int:
    """Return the raw 12-bit reading (0-4095) of one MCP3208 channel."""
    reply = spi.xfer2([0x06 | (channel >> 2), (channel & 0x03) << 6, 0])
    return ((reply[1] & 0x0F) << 8) | reply[2]


def read_average(spi: spidev.SpiDev, channel: int, samples: int) -> float:
    """Average several readings to smooth out noise."""
    total = 0
    for _ in range(samples):
        total += read_adc(spi, channel)
        time.sleep(0.01)
    return total / samples


def to_percent(raw: float, raw_dry: int, raw_wet: int) -> float:
    """Convert a raw reading to 0-100 % moisture (clamped)."""
    percent = (raw_dry - raw) / (raw_dry - raw_wet) * 100
    return max(0.0, min(100.0, percent))


def main() -> None:
    config = load_config(CONFIG_PATH)
    soil = config["soil"]
    spi_cfg = config["spi"]

    spi = spidev.SpiDev()
    spi.open(spi_cfg["bus"], spi_cfg["device"])
    spi.max_speed_hz = spi_cfg["max_speed_hz"]

    print(f"Calibration: dry={soil['raw_dry']}  wet={soil['raw_wet']}. Ctrl+C to stop.")
    try:
        while True:
            raw = read_average(spi, soil["adc_channel"], soil["samples"])
            percent = to_percent(raw, soil["raw_dry"], soil["raw_wet"])
            print(f"Soil: raw {raw:7.1f}   moisture {percent:5.1f} %")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        spi.close()


if __name__ == "__main__":
    main()
