"""Synthetic CIR / S21 round-trip and PDP statistics."""

from __future__ import annotations

import numpy as np

from echotrace.processing.cir import (
    MultipathTap,
    add_awgn,
    estimate_cir_from_s21,
    mean_excess_delay,
    power_delay_profile,
    rms_delay_spread,
    s21_from_multipath,
)


def _uniform_freqs(n: int, df: float) -> np.ndarray:
    return np.arange(n) * df


def test_s21_at_zero_freq_equals_sum_of_gains() -> None:
    """At f = 0 the phase factor is unity, so S21(0) = Σ αᵢ."""
    taps = [MultipathTap(0.5e-6, 1.0 + 0j), MultipathTap(1.0e-6, 0.3 + 0.4j)]
    freqs = _uniform_freqs(1000, 100e3)
    s21 = s21_from_multipath(taps, freqs)
    np.testing.assert_allclose(s21[0], sum(t.complex_gain for t in taps), rtol=1e-12)


def test_single_tap_round_trip_rect() -> None:
    """One grid-aligned tap is recovered with the exact complex amplitude (rect window)."""
    n, df = 1000, 100e3
    freqs = _uniform_freqs(n, df)
    tau, alpha = 1.0e-6, 0.7 + 0.3j

    s21 = s21_from_multipath([MultipathTap(tau, alpha)], freqs)
    delay, cir = estimate_cir_from_s21(s21, df_hz=df, window="rect", oversample=4)

    peak_idx = int(np.argmax(np.abs(cir)))
    assert abs(delay[peak_idx] - tau) < 1e-12
    np.testing.assert_allclose(cir[peak_idx], alpha, rtol=1e-10)


def test_pdp_zero_input_is_safe() -> None:
    delay = np.linspace(0.0, 1e-6, 10)
    pdp = np.zeros(10)
    assert mean_excess_delay(delay, pdp) == 0.0
    assert rms_delay_spread(delay, pdp) == 0.0


def test_pdp_statistics_match_analytical() -> None:
    """Equal-power taps at 0 and 2 μs → mean = 1 μs, RMS = 1 μs."""
    delay = np.array([0.0, 2.0e-6])
    pdp = np.array([1.0, 1.0])
    assert abs(mean_excess_delay(delay, pdp) - 1.0e-6) < 1e-15
    assert abs(rms_delay_spread(delay, pdp) - 1.0e-6) < 1e-15


def test_estimated_pdp_recovers_known_delay_spread() -> None:
    """Build a 2-tap channel, run estimate→PDP→RMS, expect ≈ 1 μs."""
    n, df = 1000, 100e3
    freqs = _uniform_freqs(n, df)
    taps = [MultipathTap(0.0, 1.0 + 0j), MultipathTap(2.0e-6, 1.0 + 0j)]
    s21 = s21_from_multipath(taps, freqs)
    delay, cir = estimate_cir_from_s21(s21, df_hz=df, window="rect", oversample=4)

    pdp = power_delay_profile(cir)
    mask = delay < 4.0e-6  # restrict to the unambiguous analysis window
    rms = rms_delay_spread(delay[mask], pdp[mask])
    assert 0.8e-6 < rms < 1.2e-6


def test_awgn_achieves_target_snr() -> None:
    rng = np.random.default_rng(42)
    x = np.ones(20_000, dtype=complex)
    y = add_awgn(x, snr_db=10.0, rng=rng)
    measured = float(np.mean(np.abs(y - x) ** 2))
    expected = 10.0 ** (-10.0 / 10.0)
    assert abs(measured / expected - 1.0) < 0.05
