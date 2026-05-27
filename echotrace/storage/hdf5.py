"""HDF5 persistence for measurement runs.

Layout for a single run file:

    file.h5
    /                       attrs: timestamp_iso, config_json, metadata_json
    /raw/<name>             one dataset per raw acquisition array
    /processed/<name>       one dataset per processed-output array

Config and metadata are serialized as JSON strings on the root group so the
file is self-describing and reproducible without external sidecar files.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import h5py
import numpy as np


def save_measurement(
    path: str | Path,
    *,
    raw: Mapping[str, np.ndarray] | None = None,
    processed: Mapping[str, np.ndarray] | None = None,
    config: Mapping[str, Any] | None = None,
    metadata: Mapping[str, Any] | None = None,
    compression: str | None = "gzip",
) -> Path:
    """Write one measurement run to an HDF5 file. Returns the file path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with h5py.File(path, "w") as f:
        f.attrs["timestamp_iso"] = datetime.now(timezone.utc).isoformat()
        f.attrs["config_json"] = json.dumps(config or {}, default=str)
        f.attrs["metadata_json"] = json.dumps(metadata or {}, default=str)

        if raw:
            grp = f.create_group("raw")
            for name, arr in raw.items():
                _create_dataset(grp, name, arr, compression)
        if processed:
            grp = f.create_group("processed")
            for name, arr in processed.items():
                _create_dataset(grp, name, arr, compression)

    return path


def load_measurement(path: str | Path) -> dict[str, Any]:
    """Read a measurement run back from HDF5."""
    path = Path(path)
    out: dict[str, Any] = {"raw": {}, "processed": {}}

    with h5py.File(path, "r") as f:
        out["timestamp_iso"] = f.attrs.get("timestamp_iso", "")
        out["config"] = json.loads(f.attrs.get("config_json", "{}"))
        out["metadata"] = json.loads(f.attrs.get("metadata_json", "{}"))
        for group in ("raw", "processed"):
            if group in f:
                for name in f[group]:
                    out[group][name] = f[group][name][...]

    return out


def _create_dataset(
    group: h5py.Group, name: str, arr: np.ndarray, compression: str | None
) -> None:
    arr = np.asarray(arr)
    # Compression requires a chunked dataset and at least one element.
    use_compression = compression and arr.size > 0 and arr.ndim > 0
    kwargs: dict[str, Any] = {"data": arr}
    if use_compression:
        kwargs["compression"] = compression
    group.create_dataset(name, **kwargs)
