"""Instrument abstraction layer.

Upper layers (`measurements`, `processing`) must only import from
`echotrace.drivers.base` so that swapping hardware does not propagate.
"""

from echotrace.drivers.base import InstrumentDriver

__all__ = ["InstrumentDriver"]
