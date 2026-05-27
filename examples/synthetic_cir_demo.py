"""Synthetic multipath → CIR → PDP demo.

Builds a 3-tap channel (LOS + two reflections), simulates the S21 sweep with
AWGN, estimates the CIR via Hann-windowed IFFT, and plots both the spectrum
and the resulting power delay profile against the known tap positions. The
figure produced here is the headline image in the README.

Run:
    python examples/synthetic_cir_demo.py [--snr-db 25] [--out PATH]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from echotrace.processing import (
    MultipathTap,
    add_awgn,
    estimate_cir_from_s21,
    mean_excess_delay,
    power_delay_profile,
    rms_delay_spread,
    s21_from_multipath,
)


def main(out_path: Path | None = None, snr_db: float = 25.0, seed: int = 0) -> Path:
    true_taps = [
        MultipathTap(delay_s=0.10e-6, complex_gain=1.0 + 0.0j),
        MultipathTap(delay_s=0.60e-6, complex_gain=0.5 * np.exp(1j * np.pi / 3)),
        MultipathTap(delay_s=1.40e-6, complex_gain=0.25 * np.exp(-1j * np.pi / 4)),
    ]

    n, df = 1024, 100e3  # ≈ 102.4 MHz BW, max unambiguous delay 10 μs
    freqs = np.arange(n) * df
    rng = np.random.default_rng(seed)
    s21 = add_awgn(s21_from_multipath(true_taps, freqs), snr_db=snr_db, rng=rng)

    delay, cir = estimate_cir_from_s21(s21, df_hz=df, window="hann", oversample=4)
    view = delay < 3.0e-6
    d_us = delay[view] * 1e6
    pdp = power_delay_profile(cir[view])
    pdp_db = 10.0 * np.log10(np.maximum(pdp / pdp.max(), 1e-9))

    # Compute moments only over samples above -30 dB so noise floor does not
    # dominate the second moment.
    sig_mask = pdp_db > -30.0
    mean_ns = mean_excess_delay(delay[view][sig_mask], pdp[sig_mask]) * 1e9
    rms_ns = rms_delay_spread(delay[view][sig_mask], pdp[sig_mask]) * 1e9

    plt.rcParams.update(
        {
            "figure.dpi": 130,
            "axes.grid": True,
            "grid.alpha": 0.3,
            "font.size": 10,
        }
    )
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    ax = axes[0]
    ax.plot(freqs * 1e-6, 20.0 * np.log10(np.abs(s21) + 1e-12), lw=0.9)
    ax.set_xlabel("Frequency [MHz]")
    ax.set_ylabel(r"$|S_{21}|$ [dB]")
    ax.set_title(f"Simulated S21 (3 taps, SNR = {snr_db:.0f} dB)")

    ax = axes[1]
    ax.plot(d_us, pdp_db, lw=1.0, label="estimated PDP")
    for i, tap in enumerate(true_taps):
        ax.axvline(
            tap.delay_s * 1e6,
            color="C3",
            lw=0.8,
            ls="--",
            alpha=0.7,
            label="true taps" if i == 0 else None,
        )
    ax.set_xlim(0, 3)
    ax.set_ylim(-60, 5)
    ax.set_xlabel(r"Delay $\tau$ [$\mu$s]")
    ax.set_ylabel("PDP [dB, peak-normalized]")
    ax.set_title("Power delay profile")
    ax.legend(loc="upper right", framealpha=0.95)
    ax.text(
        0.97,
        0.06,
        f"mean excess delay = {mean_ns:.0f} ns\nRMS delay spread = {rms_ns:.0f} ns",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="0.7"),
    )

    fig.tight_layout()

    if out_path is None:
        out_path = (
            Path(__file__).resolve().parents[1] / "docs" / "img" / "synthetic_cir_demo.png"
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    print(f"saved → {out_path}")
    print(f"channel: mean excess delay = {mean_ns:.1f} ns, RMS = {rms_ns:.1f} ns")
    return out_path


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="EchoTrace synthetic CIR/PDP demo")
    p.add_argument("--out", type=Path, default=None, help="output image path")
    p.add_argument("--snr-db", type=float, default=25.0, help="AWGN SNR in dB")
    p.add_argument("--seed", type=int, default=0, help="RNG seed")
    return p.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    main(out_path=args.out, snr_db=args.snr_db, seed=args.seed)
