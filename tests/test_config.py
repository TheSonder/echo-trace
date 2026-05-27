"""Tests for the YAML config loader and pydantic schema."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from echotrace.core import (
    EchoTraceConfig,
    InstrumentType,
    MeasurementKind,
    StorageFormat,
    load_config,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_YAML = REPO_ROOT / "configs" / "example.yaml"


def test_example_yaml_loads() -> None:
    cfg = load_config(EXAMPLE_YAML)
    assert cfg.instrument.type is InstrumentType.FIELDFOX
    assert cfg.measurement.kind is MeasurementKind.SPECTRUM
    assert cfg.measurement.center_freq_hz == 28.0e9
    assert cfg.output.format is StorageFormat.HDF5


def test_unknown_field_is_rejected(tmp_path: Path) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text(
        "instrument:\n"
        "  type: fieldfox\n"
        "  visa_address: TCPIP0::1.2.3.4::INSTR\n"
        "  not_a_real_field: 1\n"
        "measurement:\n"
        "  kind: spectrum\n"
        "  center_freq_hz: 1e9\n"
        "  span_hz: 1e6\n",
        encoding="utf-8",
    )
    with pytest.raises(ValidationError):
        load_config(bad)


def test_cir_kind_requires_cir_block() -> None:
    with pytest.raises(ValueError, match="cir"):
        EchoTraceConfig.model_validate(
            {
                "instrument": {
                    "type": "fieldfox",
                    "visa_address": "TCPIP0::1.2.3.4::INSTR",
                },
                "measurement": {
                    "kind": "cir",
                    "center_freq_hz": 28e9,
                    "span_hz": 100e6,
                },
            }
        )


def test_cir_kind_with_block_loads() -> None:
    cfg = EchoTraceConfig.model_validate(
        {
            "instrument": {
                "type": "fieldfox",
                "visa_address": "TCPIP0::1.2.3.4::INSTR",
            },
            "measurement": {
                "kind": "cir",
                "center_freq_hz": 28e9,
                "span_hz": 100e6,
            },
            "cir": {"bandwidth_hz": 100e6, "num_taps": 512, "window": "hamming"},
        }
    )
    assert cfg.cir is not None
    assert cfg.cir.num_taps == 512
    assert cfg.cir.window == "hamming"


def test_negative_frequency_rejected() -> None:
    with pytest.raises(ValidationError):
        EchoTraceConfig.model_validate(
            {
                "instrument": {
                    "type": "fieldfox",
                    "visa_address": "TCPIP0::1.2.3.4::INSTR",
                },
                "measurement": {
                    "kind": "spectrum",
                    "center_freq_hz": -1.0,
                    "span_hz": 1e6,
                },
            }
        )
