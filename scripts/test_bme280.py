"""Hardware test: BME280 air sensor through the plantpi driver. Ctrl+C to stop."""

import time
from pathlib import Path

from plantpi.config import load_config
from plantpi.hardware.bme280 import Bme280, open_bme280_sampler
from plantpi.hardware.errors import SensorError
from plantpi.hardware.i2c import Smbus2Bus

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.toml"


def main() -> None:
    config = load_config(CONFIG_PATH)
    bus = Smbus2Bus(config.i2c.bus)
    address = config.i2c.bme280_address
    sensor = Bme280(open_bme280_sampler(bus, address), address)

    print("Reading air every second. Breathe on the sensor to see humidity rise. Ctrl+C to stop.")
    try:
        while True:
            try:
                air = sensor.read()
                print(
                    f"Temp: {air.temperature_c:5.1f} °C   "
                    f"Humidity: {air.humidity_percent:5.1f} %   "
                    f"Pressure: {air.pressure_hpa:7.1f} hPa"
                )
            except SensorError as e:
                print(f"Air: ERROR {e}")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        bus.close()


if __name__ == "__main__":
    main()
