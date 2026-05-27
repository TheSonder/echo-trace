"""Synthetic multipath channels for unit tests and demos.

Provides analytic ground truth: a list of `MultipathTap`s can be converted to
a frequency-domain S21 sweep that mirrors what a VNA would measure under that
channel, allowing every downstream algorithm to be validated against known
delays and amplitudes.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class MultipathTap:
    """A single discrete multipath component."""

    delay_s: float
    complex_gain: complex


def s21_from_multipath(
    taps: list[MultipathTap],
    freqs_hz: np.ndarray,
) -> np.ndarray:
    """Build S21(f) for a sum of discrete multipaths.

    S21(f) = Σ_i αᵢ · exp(-j 2π f τᵢ)
    """
    f = np.asarray(freqs_hz, dtype=float)
    s21 = np.zeros_like(f, dtype=complex)
    for tap in taps:
        s21 += tap.complex_gain * np.exp(-1j * 2.0 * np.pi * f * tap.delay_s)
    return s21


def add_awgn(
    x: np.ndarray,
    snr_db: float,
    *,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Add complex AWGN at the requested SNR relative to signal power."""
    rng = rng if rng is not None else np.random.default_rng()
    sig_power = float(np.mean(np.abs(x) ** 2))
    if sig_power == 0.0:
        return x.copy()
    noise_power = sig_power / (10.0 ** (snr_db / 10.0))
    noise = rng.standard_normal(x.shape) + 1j * rng.standard_normal(x.shape)
    noise *= np.sqrt(noise_power / 2.0)
    return x + noise
