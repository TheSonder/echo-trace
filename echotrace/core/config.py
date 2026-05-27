"""Configuration schema and YAML loader for EchoTrace.

YAML files under `configs/` describe a measurement campaign. They are parsed
and validated against pydantic models so that schema errors fail loudly at
load time rather than partway through a measurement.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, PositiveFloat, PositiveInt


class InstrumentType(str, Enum):
    FIELDFOX = "fieldfox"
    USRP = "usrp"
    SIMULATOR = "simulator"


class MeasurementKind(str, Enum):
    SPECTRUM = "spectrum"
    POWER = "power"
    CIR = "cir"


class StorageFormat(str, Enum):
    HDF5 = "hdf5"
    MAT = "mat"
    CSV = "csv"


class InstrumentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: InstrumentType
    visa_address: str
    timeout_ms: PositiveInt = 5000


class MeasurementConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: MeasurementKind
    center_freq_hz: PositiveFloat
    span_hz: PositiveFloat
    resolution_bw_hz: PositiveFloat | None = None
    num_points: PositiveInt = 1001
    averaging: PositiveInt = 1


class CIRConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bandwidth_hz: PositiveFloat
    num_taps: PositiveInt = 256
    window: Literal["hann", "hamming", "blackman", "rect"] = "hann"


class OutputConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    root: Path = Path("./data")
    format: StorageFormat = StorageFormat.HDF5
    store_metadata: bool = True


class EchoTraceConfig(BaseModel):
    """Top-level schema matching the YAML files in `configs/`."""

    model_config = ConfigDict(extra="forbid")

    instrument: InstrumentConfig
    measurement: MeasurementConfig
    cir: CIRConfig | None = None
    output: OutputConfig = Field(default_factory=OutputConfig)

    def model_post_init(self, _context: Any) -> None:
        if self.measurement.kind == MeasurementKind.CIR and self.cir is None:
            raise ValueError("`cir` block is required when measurement.kind == 'cir'")


def load_config(path: str | Path) -> EchoTraceConfig:
    """Load and validate a YAML config file."""
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return EchoTraceConfig.model_validate(data)
