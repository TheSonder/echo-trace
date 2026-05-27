"""Delay estimation — peak picking and Högbom CLEAN."""

from __future__ import annotations

import numpy as np

from echotrace.processing.cir import (
    MultipathTap,
    estimate_cir_from_s21,
    s21_from_multipath,
)
from echotrace.processing.delay_estimation import clean, pick_peaks


def _uniform_freqs(n: int, df: float) -> np.ndarray:
    return np.arange(n) * df


def test_peak_picking_finds_well_separated_taps() -> None:
    n, df = 1000, 100e3
    freqs = _uniform_freqs(n, df)
    true_taps = [
        MultipathTap(0.5e-6, 1.0 + 0j),
        MultipathTap(2.0e-6, 0.6 + 0.3j),
        MultipathTap(5.0e-6, 0.3 + 0j),
    ]
    s21 = s21_from_multipath(true_taps, freqs)
    delay, cir = estimate_cir_from_s21(s21, df_hz=df, window="hann", oversample=4)

    peaks = pick_peaks(delay, cir, threshold_db=-20, min_separation_s=200e-9)
    assert len(peaks) >= 3
    for tap in true_taps:
        nearest = min(peaks, key=lambda p: abs(p.delay_s - tap.delay_s))
        assert abs(nearest.delay_s - tap.delay_s) < 100e-9


def test_peak_picking_zero_signal_returns_empty() -> None:
    delay = np.linspace(0.0, 1e-6, 100)
    cir = np.zeros(100, dtype=complex)
    assert pick_peaks(delay, cir) == []


def test_clean_recovers_three_taps_with_hann_window() -> None:
    n, df = 1000, 100e3
    freqs = _uniform_freqs(n, df)
    true_taps = [
        MultipathTap(0.5e-6, 1.0 + 0j),
        MultipathTap(1.5e-6, 0.6 + 0j),
        MultipathTap(3.0e-6, 0.3 + 0j),
    ]
    s21 = s21_from_multipath(true_taps, freqs)
    delay, cir = estimate_cir_from_s21(s21, df_hz=df, window="hann", oversample=4)

    estimates = clean(
        delay,
        cir,
        df_hz=df,
        window_used="hann",
        n_freqs=n,
        threshold_db=-25,
        max_iter=200,
        gain=0.5,
    )

    for tap in true_taps:
        nearest = min(estimates, key=lambda p: abs(p.delay_s - tap.delay_s))
        assert abs(nearest.delay_s - tap.delay_s) < 50e-9, (
            f"missed τ={tap.delay_s * 1e6:.2f}μs; "
            f"nearest CLEAN component at {nearest.delay_s * 1e6:.2f}μs"
        )


def test_clean_empty_residual_returns_empty() -> None:
    delay = np.linspace(0.0, 1e-6, 100)
    cir = np.zeros(100, dtype=complex)
    out = clean(delay, cir, df_hz=100e3, window_used="hann", n_freqs=25)
    assert out == []
