# Examples

Minimal, runnable scripts that demonstrate one feature each.

Available now:

- [`synthetic_cir_demo.py`](synthetic_cir_demo.py) — 3-tap synthetic channel,
  S21 with AWGN, CIR / PDP recovery, and a figure with the true tap positions
  overlaid. Hardware-free; produces the README headline image.

Planned:

- `fieldfox_spectrum.py` — single spectrum sweep, save + plot
- `fieldfox_power.py` — channel power monitoring
- `fieldfox_cir.py` — CIR capture and PDP estimation (real instrument)
- `realtime_plot.py` — pyqtgraph live view
- `export_matlab.py` — load HDF5 and export to .mat
