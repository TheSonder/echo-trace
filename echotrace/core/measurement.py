"""Abstract Measurement interface.

A `Measurement` bridges `drivers/` and `processing/`: it knows how to drive an
instrument through one acquisition (set frequencies, trigger, read traces)
and returns the resulting raw arrays. It does not process them, plot them,
or write them to disk — those concerns live elsewhere so each layer can be
swapped independently.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping

import numpy as np

from echotrace.drivers.base import InstrumentDriver


class Measurement(ABC):
    """One block of raw acquisition against a connected driver."""

    @abstractmethod
    def acquire(self, driver: InstrumentDriver) -> Mapping[str, np.ndarray]:
        """Run the acquisition and return a `{name: array}` mapping of raw data."""
