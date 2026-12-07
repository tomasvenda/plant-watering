"""Hardware test: BME280 air sensor on I2C bus 1."""

import time

import bme280
from smbus2 import SMBus

I2C_BUS = 1
ADDRESS = 0x76

with SMBus(I2C_BUS) as bus:
    calibration = bme280.load_calibration_params(bus, ADDRESS)
    while True:
        data = bme280.sample(bus, ADDRESS, calibration)
        print(
            f"Temp: {data.temperature:5.1f} °C   "
            f"Humidity: {data.humidity:5.1f} %   "
            f"Pressure: {data.pressure:7.1f} hPa"
        )
        time.sleep(1)
