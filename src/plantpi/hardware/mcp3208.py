"""MCP3208: an 8-channel, 12-bit analogue-to-digital converter (ADC) on the SPI bus."""

from typing import Protocol

from plantpi.config import SpiConfig
from plantpi.hardware.errors import SensorError


class SpiBus(Protocol):
    """Anything that can do an SPI transfer: the real spidev.SpiDev, or a fake in tests."""

    def xfer2(self, data: list[int]) -> list[int]: ...

    def close(self) -> None: ...


class Mcp3208:
    """Reads raw values (0-4095) from the MCP3208's 8 input channels (0-7)."""

    def __init__(self, spi: SpiBus) -> None:
        self._spi = spi

    def read_raw(self, channel: int) -> int:
        """Return one raw 12-bit reading from ``channel``."""
        if not 0 <= channel <= 7:
            raise ValueError(f"MCP3208 channel must be 0-7, got {channel}")
        request = [0x06 | (channel >> 2), (channel & 0x03) << 6, 0x00]
        try:
            reply = self._spi.xfer2(request)
        except OSError as e:
            raise SensorError(f"SPI transfer to the MCP3208 failed: {e}") from e
        if len(reply) != 3:
            raise SensorError(f"MCP3208 sent {len(reply)} bytes, expected 3")
        return ((reply[1] & 0x0F) << 8) | reply[2]


def open_spi(config: SpiConfig) -> SpiBus:
    """Open the real SPI bus. Only works on the Pi."""
    import spidev

    device = spidev.SpiDev()
    device.open(config.bus, config.device)
    device.max_speed_hz = config.max_speed_hz
    device.mode = 0  # SPI mode 0
    bus: SpiBus = device
    return bus
