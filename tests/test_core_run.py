"""End-to-end orchestration: Run / run_measurement with a fake driver."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import numpy as np
import pytest

from echotrace.core import EchoTraceConfig, Measurement, Run, run_measurement
from echotrace.drivers.base import InstrumentDriver
from echotrace.storage import load_measurement


class _FakeDriver(InstrumentDriver):
    """Driver double that tracks connection state."""

    def __init__(self, idn: str = "ACME,FAKE,SN1234,fw1.0") -> None:
        self._idn = idn
        self.connected = False

    def connect(self) -> None:
        self.connected = True

    def disconnect(self) -> None:
        self.connected = False

    def identify(self) -> str:
        if not self.connected:
            raise RuntimeError("driver not connected")
        return self._idn


class _FakeSpectrum(Measurement):
    """Measurement double returning a known trace."""

    def acquire(self, driver: InstrumentDriver) -> Mapping[str, np.ndarray]:
        assert isinstance(driver, _FakeDriver) and driver.connected
        return {"trace_dbm": np.linspace(-90.0, -30.0, 101)}


def _minimal_config() -> EchoTraceConfig:
    return EchoTraceConfig.model_validate(
        {
            "instrument": {
                "type": "fieldfox",
                "visa_address": "TCPIP0::1.2.3.4::INSTR",
            },
            "measurement": {
                "kind": "spectrum",
                "center_freq_hz": 28e9,
                "span_hz": 100e6,
            },
        }
    )


def test_run_in_memory_disconnects_driver() -> None:
    drv = _FakeDriver()
    run = run_measurement(_minimal_config(), driver=drv, measurement=_FakeSpectrum())

    assert isinstance(run, Run)
    assert "trace_dbm" in run.raw
    assert run.processed == {}
    assert run.metadata["instrument_idn"].startswith("ACME,FAKE")
    assert run.output_path is None
    assert run.is_persisted is False
    assert drv.connected is False


def test_run_persists_to_hdf5_with_processing(tmp_path: Path) -> None:
    drv = _FakeDriver()

    def process(raw: Mapping[str, np.ndarray]) -> Mapping[str, np.ndarray]:
        return {"peak_dbm": np.array([raw["trace_dbm"].max()])}

    out_file = tmp_path / "run.h5"
    run = run_measurement(
        _minimal_config(),
        driver=drv,
        measurement=_FakeSpectrum(),
        process=process,
        output_path=out_file,
    )

    assert run.output_path == out_file
    assert run.is_persisted is True
    np.testing.assert_array_equal(run.processed["peak_dbm"], np.array([-30.0]))

    loaded = load_measurement(out_file)
    np.testing.assert_array_equal(loaded["raw"]["trace_dbm"], run.raw["trace_dbm"])
    np.testing.assert_array_equal(loaded["processed"]["peak_dbm"], run.processed["peak_dbm"])
    assert loaded["config"]["instrument"]["type"] == "fieldfox"
    assert loaded["metadata"]["instrument_idn"].startswith("ACME,FAKE")


def test_run_disconnects_driver_on_acquisition_failure() -> None:
    drv = _FakeDriver()

    class _Boom(Measurement):
        def acquire(self, driver: InstrumentDriver) -> Mapping[str, np.ndarray]:
            raise RuntimeError("kaboom")

    with pytest.raises(RuntimeError, match="kaboom"):
        run_measurement(_minimal_config(), driver=drv, measurement=_Boom())

    assert drv.connected is False
