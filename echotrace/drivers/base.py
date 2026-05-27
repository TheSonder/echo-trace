"""Abstract base interfaces for instrument drivers.

Every concrete driver (FieldFox, USRP, generic VISA, ...) implements
`InstrumentDriver`. Measurement and processing code depends only on this
interface, never on a specific vendor backend.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType


class InstrumentDriver(ABC):
    """Common interface every instrument driver must implement."""

    @abstractmethod
    def connect(self) -> None:
        """Open the connection to the instrument."""

    @abstractmethod
    def disconnect(self) -> None:
        """Close the connection and release resources."""

    @abstractmethod
    def identify(self) -> str:
        """Return the instrument identification string (`*IDN?` or equivalent)."""

    def __enter__(self) -> "InstrumentDriver":
        self.connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.disconnect()
