"""Errors shared by all hardware drivers."""


class SensorError(RuntimeError):
    """A sensor could not be read: loose wire, wrong address, bus error..."""
