"""The I2C bus: two shared wires (SDA, SCL) that the BME280 and BH1750 both use."""

from typing import Protocol

from smbus2 import SMBus, i2c_msg


class I2cBus(Protocol):
    """What our drivers need from the I2C bus: the real one below, or a fake in tests."""

    def write_byte(self, address: int, value: int) -> None: ...

    def read_bytes(self, address: int, count: int) -> list[int]: ...

    def close(self) -> None: ...


class Smbus2Bus:
    """The real I2C bus, through the smbus2 library. Only works on the Pi."""

    def __init__(self, bus_number: int) -> None:
        self.smbus = SMBus(bus_number)

    def write_byte(self, address: int, value: int) -> None:
        self.smbus.write_byte(address, value)

    def read_bytes(self, address: int, count: int) -> list[int]:
        msg = i2c_msg.read(address, count)
        self.smbus.i2c_rdwr(msg)
        # smbus2's type information wrongly says iterating gives one int, so mypy can't
        # check this line. It really gives one int per byte read.
        values: list[int] = list(msg)  # type: ignore[call-overload]
        return values

    def close(self) -> None:
        self.smbus.close()
