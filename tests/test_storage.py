"""Tests for the HDF5 storage layer."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from echotrace.storage import (
    collect_environment_metadata,
    load_measurement,
    save_measurement,
)


def test_roundtrip(tmp_path: Path) -> None:
    raw = {"trace": np.linspace(-90.0, -30.0, 1001)}
    processed = {"pdp": np.abs(np.fft.ifft(np.ones(256, dtype=complex)))}
    config = {"instrument": {"type": "fieldfox"}, "measurement": {"kind": "spectrum"}}
    metadata = {"hostname": "test-host", "operator": "ci"}

    path = save_measurement(
        tmp_path / "run.h5",
        raw=raw,
        processed=processed,
        config=config,
        metadata=metadata,
    )
    assert path.exists()

    out = load_measurement(path)
    np.testing.assert_array_equal(out["raw"]["trace"], raw["trace"])
    np.testing.assert_array_equal(out["processed"]["pdp"], processed["pdp"])
    assert out["config"]["instrument"]["type"] == "fieldfox"
    assert out["metadata"]["operator"] == "ci"
    assert out["timestamp_iso"]


def test_save_creates_parent_dirs(tmp_path: Path) -> None:
    target = tmp_path / "deep" / "nested" / "run.h5"
    save_measurement(target, raw={"x": np.arange(10)})
    assert target.exists()


def test_empty_payload_is_legal(tmp_path: Path) -> None:
    path = save_measurement(tmp_path / "empty.h5")
    out = load_measurement(path)
    assert out["raw"] == {}
    assert out["processed"] == {}
    assert out["config"] == {}
    assert out["metadata"] == {}


def test_environment_metadata_has_required_keys() -> None:
    md = collect_environment_metadata(instrument_idn="Keysight,N9951A,...,A.10.10")
    for key in (
        "timestamp_utc",
        "hostname",
        "platform",
        "python_version",
        "echotrace_version",
        "instrument_idn",
    ):
        assert key in md
    assert md["instrument_idn"].startswith("Keysight")
