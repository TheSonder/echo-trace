"""Signal-processing algorithms — instrument-agnostic."""

from echotrace.processing.cir import (
    MultipathTap,
    add_awgn,
    estimate_cir_from_s21,
    mean_excess_delay,
    power_delay_profile,
    rms_delay_spread,
    s21_from_multipath,
)
from echotrace.processing.delay_estimation import DelayEstimate, clean, pick_peaks

__all__ = [
    "DelayEstimate",
    "MultipathTap",
    "add_awgn",
    "clean",
    "estimate_cir_from_s21",
    "mean_excess_delay",
    "pick_peaks",
    "power_delay_profile",
    "rms_delay_spread",
    "s21_from_multipath",
]
