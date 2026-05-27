"""Power delay profile and first-/second-moment channel statistics."""

from __future__ import annotations

import numpy as np


def power_delay_profile(cir: np.ndarray) -> np.ndarray:
    """|h(τ)|² — the power delay profile of a complex CIR."""
    return np.abs(np.asarray(cir)) ** 2


def mean_excess_delay(delay_s: np.ndarray, pdp: np.ndarray) -> float:
    """First moment of the PDP, in seconds.

    Returns 0.0 if the PDP integrates to zero.
    """
    delay_s = np.asarray(delay_s, dtype=float)
    pdp = np.asarray(pdp, dtype=float)
    total = pdp.sum()
    if total == 0.0:
        return 0.0
    return float(np.sum(delay_s * pdp) / total)


def rms_delay_spread(delay_s: np.ndarray, pdp: np.ndarray) -> float:
    """sqrt of the variance of delay weighted by the PDP, in seconds."""
    delay_s = np.asarray(delay_s, dtype=float)
    pdp = np.asarray(pdp, dtype=float)
    total = pdp.sum()
    if total == 0.0:
        return 0.0
    mean = float(np.sum(delay_s * pdp) / total)
    var = float(np.sum((delay_s - mean) ** 2 * pdp) / total)
    return float(np.sqrt(max(var, 0.0)))
