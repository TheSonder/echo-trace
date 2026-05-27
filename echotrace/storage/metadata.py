"""Collect environment metadata for reproducibility.

Captures hostname, OS, Python version, EchoTrace version, UTC timestamp,
and (optionally) the instrument identification string. Stored alongside
every measurement so a result can be traced back to the exact rig that
produced it.
"""

from __future__ import annotations

import platform
import sys
from datetime import datetime, timezone
from typing import Any

import echotrace


def collect_environment_metadata(
    *,
    instrument_idn: str | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Snapshot the current environment as a JSON-serializable dict."""
    md: dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "hostname": platform.node(),
        "platform": platform.platform(),
        "python_version": sys.version.split()[0],
        "echotrace_version": echotrace.__version__,
    }
    if instrument_idn is not None:
        md["instrument_idn"] = instrument_idn
    if extra:
        md.update(extra)
    return md
