"""Hardware test: BH1750 light sensor on I2C bus 1, address 0x23."""
import time

from smbus2 import SMBus, i2c_msg

I2C_BUS = 1
ADDRESS = 0x23
CONTINUOUS_HIGH_RES = 0x10  # measure continuously, 1 lux resolution


def read_lux(bus: SMBus) -> float:
    msg = i2c_msg.read(ADDRESS, 2)
    bus.i2c_rdwr(msg)
    high, low = list(msg)
    return ((high << 8) | low) / 1.2  


with SMBus(I2C_BUS) as bus:
    bus.write_byte(ADDRESS, CONTINUOUS_HIGH_RES)
    time.sleep(0.2)  # first measurement takes ~180 ms
    while True:
        print(f"Light: {read_lux(bus):8.1f} lux")
        time.sleep(1)