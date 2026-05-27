"""Channel impulse response estimation from a frequency-domain sweep.

Assumes a uniformly spaced S21 sweep `s21[k]` at frequencies fₖ = f₀ + k·df.
The IFFT recovers the time-domain response; an optional taper (Hann / Hamming
/ Blackman) trades main-lobe width for side-lobe rejection, and oversampling
zero-pads in frequency to refine the delay grid.

Output convention: for `window="rect"` and a single integer-grid tap of
complex amplitude α, the recovered CIR has a peak exactly equal to α
regardless of `oversample`.
"""

from __future__ import annotations

from typing import Literal

import numpy as np
from scipy.signal.windows import blackman, hamming, hann

WindowKind = Literal["hann", "hamming", "blackman", "rect"]


def build_window(kind: WindowKind, n: int) -> np.ndarray:
    """Return the analysis window. Public so other modules (e.g. CLEAN) share it."""
    if kind == "hann":
        return hann(n, sym=False)
    if kind == "hamming":
        return hamming(n, sym=False)
    if kind == "blackman":
        return blackman(n, sym=False)
    if kind == "rect":
        return np.ones(n)
    raise ValueError(f"Unknown window kind: {kind!r}")


def estimate_cir_from_s21(
    s21: np.ndarray,
    *,
    df_hz: float,
    window: WindowKind = "hann",
    oversample: int = 1,
) -> tuple[np.ndarray, np.ndarray]:
    """Recover the channel impulse response from a uniformly-spaced S21 sweep.

    Parameters
    ----------
    s21 :
        Complex S21 samples at frequencies fₖ = f₀ + k · `df_hz`.
    df_hz :
        Frequency spacing between adjacent S21 samples, in Hz.
    window :
        Spectral taper applied before the IFFT.
    oversample :
        Zero-pad factor in frequency. Final IFFT length is len(s21)·oversample.

    Returns
    -------
    (delay_seconds, complex_cir) — both arrays of length len(s21)·oversample.
    """
    s21 = np.asarray(s21, dtype=complex)
    n = s21.size
    if n < 2:
        raise ValueError("Need at least 2 frequency samples")
    if oversample < 1:
        raise ValueError("oversample must be >= 1")
    if df_hz <= 0.0:
        raise ValueError("df_hz must be positive")

    w = build_window(window, n)
    n_fft = n * oversample
    cir = np.fft.ifft(s21 * w, n=n_fft) * (n_fft / n)
    dt = 1.0 / (n_fft * df_hz)
    delay = np.arange(n_fft) * dt
    return delay, cir
