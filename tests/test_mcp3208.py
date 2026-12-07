"""Tests for the MCP3208 driver, using a fake SPI bus instead of the real chip."""

import pytest

from plantpi.hardware.errors import SensorError
from plantpi.hardware.mcp3208 import Mcp3208


class FakeSpi:
    """Pretends to be the chip: records what was sent, answers with a chosen value."""

    def __init__(self, value: int = 2500, *, fail: bool = False, reply_length: int = 3) -> None:
        self.value = value
        self.fail = fail
        self.reply_length = reply_length
        self.sent: list[list[int]] = []

    def xfer2(self, data: list[int]) -> list[int]:
        if self.fail:
            raise OSError("bus error")
        self.sent.append(data)
        reply = [0x00, (self.value >> 8) & 0x0F, self.value & 0xFF]
        return reply[: self.reply_length]

    def close(self) -> None:
        pass


@pytest.mark.parametrize(
    ("channel", "expected_bytes"),
    [
        (0, [0x06, 0x00, 0x00]),
        (3, [0x06, 0xC0, 0x00]),
        (4, [0x07, 0x00, 0x00]),
        (7, [0x07, 0xC0, 0x00]),
    ],
)
def test_sends_the_right_bytes_for_each_channel(channel: int, expected_bytes: list[int]) -> None:
    spi = FakeSpi()
    Mcp3208(spi).read_raw(channel)
    assert spi.sent == [expected_bytes]


@pytest.mark.parametrize("value", [0, 1, 1970, 2888, 4095])
def test_decodes_the_12_bit_reply(value: int) -> None:
    assert Mcp3208(FakeSpi(value)).read_raw(0) == value


@pytest.mark.parametrize("channel", [-1, 8])
def test_rejects_channels_that_do_not_exist(channel: int) -> None:
    with pytest.raises(ValueError, match="0-7"):
        Mcp3208(FakeSpi()).read_raw(channel)


def test_bus_error_becomes_sensor_error() -> None:
    with pytest.raises(SensorError, match="SPI transfer"):
        Mcp3208(FakeSpi(fail=True)).read_raw(0)


def test_short_reply_becomes_sensor_error() -> None:
    with pytest.raises(SensorError, match="expected 3"):
        Mcp3208(FakeSpi(reply_length=2)).read_raw(0)
