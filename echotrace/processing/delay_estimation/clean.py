"""Högbom-style CLEAN deconvolution on a CIR.

Iteratively locates the strongest peak in the residual, synthesizes the
point-source response (the same window/grid used by `estimate_cir_from_s21`),
and subtracts a `gain` fraction of the implied tap's contribution. Components
sharing a delay bin are accumulated so the final amplitudes converge to the
true tap amplitudes after enough iterations.
"""

from __future__ import annotations

import numpy as np

from echotrace.processing.cir.estimate import WindowKind, build_window
from echotrace.processing.delay_estimation.peak_picking import DelayEstimate


def clean(
    delay_s: np.ndarray,
    cir: np.ndarray,
    *,
    df_hz: float,
    window_used: WindowKind,
    n_freqs: int,
    threshold_db: float = -30.0,
    max_iter: int = 100,
    gain: float = 0.5,
) -> list[DelayEstimate]:
    """Run Högbom CLEAN on a CIR and return the recovered components.

    Parameters
    ----------
    delay_s, cir :
        Output of `estimate_cir_from_s21`.
    df_hz, window_used, n_freqs :
        Must match the parameters used to compute `cir`.
    threshold_db :
        Stop when the residual peak falls this far below the initial peak.
    max_iter :
        Hard cap on iterations.
    gain :
        Loop gain in (0, 1]. Smaller is more stable but needs more iterations.
    """
    if not (0.0 < gain <= 1.0):
        raise ValueError("gain must be in (0, 1]")

    delay_s = np.asarray(delay_s, dtype=float)
    cir = np.asarray(cir, dtype=complex)
    n_fft = cir.size
    w = build_window(window_used, n_freqs)
    freqs = np.arange(n_freqs) * df_hz
    scale = n_fft / n_freqs  # matches the normalization in estimate_cir_from_s21

    residual = cir.copy()
    peak0 = float(np.abs(residual).max())
    if peak0 == 0.0:
        return []
    thr = peak0 * 10.0 ** (threshold_db / 20.0)

    components: dict[int, complex] = {}

    for _ in range(max_iter):
        idx = int(np.argmax(np.abs(residual)))
        if np.abs(residual[idx]) < thr:
            break

        tau = float(delay_s[idx])
        template = np.fft.ifft(w * np.exp(-1j * 2.0 * np.pi * freqs * tau), n=n_fft) * scale
        alpha = residual[idx] / template[idx]
        residual = residual - gain * alpha * template
        components[idx] = components.get(idx, 0 + 0j) + gain * alpha

    return [
        DelayEstimate(delay_s=float(delay_s[i]), amplitude=complex(a))
        for i, a in sorted(components.items(), key=lambda kv: kv[0])
    ]
