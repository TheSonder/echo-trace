"""Channel impulse response — synthetic signals, estimation, statistics."""

from echotrace.processing.cir.estimate import (
    WindowKind,
    build_window,
    estimate_cir_from_s21,
)
from echotrace.processing.cir.pdp import (
    mean_excess_delay,
    power_delay_profile,
    rms_delay_spread,
)
from echotrace.processing.cir.synthetic import (
    MultipathTap,
    add_awgn,
    s21_from_multipath,
)

__all__ = [
    "MultipathTap",
    "WindowKind",
    "add_awgn",
    "build_window",
    "estimate_cir_from_s21",
    "mean_excess_delay",
    "power_delay_profile",
    "rms_delay_spread",
    "s21_from_multipath",
]
