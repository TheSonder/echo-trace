"""Threshold-and-distance peak picking on a complex CIR / |h(τ)|."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.signal import find_peaks


@dataclass(frozen=True)
class DelayEstimate:
    """An estimated multipath component."""

    delay_s: float
    amplitude: complex


def pick_peaks(
    delay_s: np.ndarray,
    cir: np.ndarray,
    *,
    threshold_db: float = -30.0,
    min_separation_s: float | None = None,
) -> list[DelayEstimate]:
    """Find dominant peaks in |cir|.

    Parameters
    ----------
    delay_s :
        Monotonic delay axis (seconds) matching `cir`.
    cir :
        Complex CIR samples.
    threshold_db :
        Detection threshold relative to the global peak, in dB. Negative values
        mean "below the peak" (e.g. -30 keeps peaks within 30 dB of the strongest).
    min_separation_s :
        Optional minimum gap between peaks, converted to bin distance internally.
    """
    delay_s = np.asarray(delay_s, dtype=float)
    cir = np.asarray(cir, dtype=complex)
    mag = np.abs(cir)

    if mag.size == 0 or mag.max() == 0.0:
        return []

    threshold_lin = mag.max() * 10.0 ** (threshold_db / 20.0)

    distance: int | None = None
    if min_separation_s is not None and delay_s.size > 1:
        dt = float(delay_s[1] - delay_s[0])
        if dt > 0.0:
            distance = max(1, int(round(min_separation_s / dt)))

    idx, _ = find_peaks(mag, height=threshold_lin, distance=distance)
    return [
        DelayEstimate(delay_s=float(delay_s[i]), amplitude=complex(cir[i]))
        for i in idx
    ]
