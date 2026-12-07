"""Hardware test: soil moisture through the plantpi driver. Ctrl+C to stop."""

import time
from pathlib import Path

from plantpi.config import load_config
from plantpi.hardware.errors import SensorError
from plantpi.hardware.mcp3208 import Mcp3208, open_spi
from plantpi.hardware.soil import SoilSensor, raw_to_percent

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.toml"


def main() -> None:
    config = load_config(CONFIG_PATH)
    spi = open_spi(config.spi)
    sensor = SoilSensor(Mcp3208(spi), config.soil)

    print(f"Calibration: dry={config.soil.raw_dry}  wet={config.soil.raw_wet}. Ctrl+C to stop.")
    try:
        while True:
            try:
                raw = sensor.read_raw()
                percent = raw_to_percent(raw, config.soil.raw_dry, config.soil.raw_wet)
                print(f"Soil: raw {raw:7.1f}   moisture {percent:5.1f} %")
            except SensorError as e:
                print(f"Soil: ERROR {e}")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        spi.close()


if __name__ == "__main__":
    main()
