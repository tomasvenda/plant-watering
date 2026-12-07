"""Tests for the BH1750 light sensor, using a fake I2C bus."""

import pytest

from plantpi.hardware.bh1750 import Bh1750
from plantpi.hardware.errors import SensorError

ADDRESS = 0x23


class FakeI2cBus:
    """Records what was written, answers reads with chosen bytes."""

    def __init__(self, reply: list[int], *, fail: bool = False) -> None:
        self.reply = reply
        self.fail = fail
        self.log: list[tuple[str, int, int]] = []

    def write_byte(self, address: int, value: int) -> None:
        if self.fail:
            raise OSError("no acknowledgement")
        self.log.append(("write", address, value))

    def read_bytes(self, address: int, count: int) -> list[int]:
        self.log.append(("read", address, count))
        return self.reply[:count]

    def close(self) -> None:
        pass


class RecordSleeps:
    def __init__(self) -> None:
        self.seconds: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.seconds.append(seconds)


def test_asks_for_one_measurement_waits_then_reads_two_bytes() -> None:
    bus, sleeps = FakeI2cBus([0x01, 0x2C]), RecordSleeps()
    Bh1750(bus, ADDRESS, sleep=sleeps).read_lux()
    assert bus.log == [("write", ADDRESS, 0x20), ("read", ADDRESS, 2)]
    assert sleeps.seconds == [0.18]


@pytest.mark.parametrize(
    ("reply", "lux"),
    [
        ([0x00, 0x00], 0.0),  # complete darkness
        ([0x01, 0x2C], 250.0),  # 300 counts / 1.2 = normal room light
        ([0xFF, 0xFF], 54612.5),  # the maximum: direct sunlight
    ],
)
def test_converts_raw_bytes_to_lux(reply: list[int], lux: float) -> None:
    sensor = Bh1750(FakeI2cBus(reply), ADDRESS, sleep=lambda _s: None)
    assert sensor.read_lux() == pytest.approx(lux)


def test_bus_error_becomes_sensor_error() -> None:
    sensor = Bh1750(FakeI2cBus([0, 0], fail=True), ADDRESS, sleep=lambda _s: None)
    with pytest.raises(SensorError, match="0x23 did not respond"):
        sensor.read_lux()
