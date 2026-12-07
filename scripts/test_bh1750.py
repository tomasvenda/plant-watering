"""Hardware test: BH1750 light sensor through the plantpi driver. Ctrl+C to stop."""

import time
from pathlib import Path

from plantpi.config import load_config
from plantpi.hardware.bh1750 import Bh1750
from plantpi.hardware.errors import SensorError
from plantpi.hardware.i2c import Smbus2Bus

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.toml"


def main() -> None:
    config = load_config(CONFIG_PATH)
    bus = Smbus2Bus(config.i2c.bus)
    sensor = Bh1750(bus, config.i2c.bh1750_address)

    print("Reading light every second. Cover the sensor, then shine a torch on it. Ctrl+C to stop.")
    try:
        while True:
            try:
                print(f"Light: {sensor.read_lux():8.1f} lux")
            except SensorError as e:
                print(f"Light: ERROR {e}")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        bus.close()


if __name__ == "__main__":
    main()
