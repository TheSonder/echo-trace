"""End-to-end measurement run.

A `Run` is the value object describing one acquisition: the config that
produced it, the raw arrays, the optional processed outputs, environment
metadata, and (if persisted) the file it was written to. `run_measurement`
orchestrates a driver, a measurement, an optional processing callable, and
optional HDF5 persistence into one such Run.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from echotrace.core.config import EchoTraceConfig
from echotrace.core.measurement import Measurement
from echotrace.drivers.base import InstrumentDriver
from echotrace.storage import collect_environment_metadata, save_measurement

ProcessFn = Callable[[Mapping[str, np.ndarray]], Mapping[str, np.ndarray]]


@dataclass(frozen=True)
class Run:
    """The outcome of one measurement run."""

    config: EchoTraceConfig
    raw: Mapping[str, np.ndarray]
    processed: Mapping[str, np.ndarray]
    metadata: Mapping[str, Any]
    output_path: Path | None

    @property
    def is_persisted(self) -> bool:
        return self.output_path is not None


def run_measurement(
    config: EchoTraceConfig,
    *,
    driver: InstrumentDriver,
    measurement: Measurement,
    process: ProcessFn | None = None,
    output_path: Path | str | None = None,
) -> Run:
    """Acquire → (optionally) process → (optionally) persist a single run.

    The driver is opened on entry and closed on exit even if `measurement`
    or `process` raise, so partial failures never leave the instrument in a
    half-connected state.
    """
    with driver:
        idn = driver.identify()
        raw = dict(measurement.acquire(driver))

    processed: Mapping[str, np.ndarray] = process(raw) if process is not None else {}
    metadata = collect_environment_metadata(instrument_idn=idn)

    persisted_path: Path | None = None
    if output_path is not None:
        persisted_path = save_measurement(
            output_path,
            raw=raw,
            processed=processed,
            config=config.model_dump(mode="json"),
            metadata=metadata,
        )

    return Run(
        config=config,
        raw=raw,
        processed=dict(processed),
        metadata=metadata,
        output_path=persisted_path,
    )
