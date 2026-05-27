# EchoTrace

Open-source RF channel measurement platform.

EchoTrace targets reproducible, paper-grade measurements on Keysight N9951A
FieldFox (and, in time, USRP / RIS / ray-tracing validation workflows). It
separates instrument control, measurement logic, and signal processing so that
swapping hardware does not invalidate the analysis pipeline.

## Status

Pre-alpha. Project skeleton only — see roadmap below.

## Supported instruments (planned)

- Keysight N9951A FieldFox (SCPI over VISA) — primary target
- USRP — Phase 3
- Generic VISA — Phase 1

## Quick start (once Phase 1 lands)

```bash
pip install -e .[dev]
echo-trace spectrum --config configs/example.yaml
```

## Project layout

```
echotrace/
  core/           # experiment lifecycle, pipeline
  drivers/        # instrument abstraction (base.py + per-vendor backends)
  measurements/   # WHAT to measure: spectrum / power / CIR / PDP / calibration
  processing/     # HOW to compute: CIR, FFT, delay estimation, denoise, sync
  visualization/  # matplotlib (paper figures) + pyqtgraph (real-time)
  storage/        # HDF5 primary, plus MATLAB / CSV exporters
  gui/            # PyQt UI (Phase 3)
  cli/            # `echo-trace ...` entry points
  utils/
```

Data layout for one measurement campaign:

```
data/<campaign>/
  raw/
  processed/
  metadata.json
  config.yaml
```

## Roadmap

- **Phase 1** — drivers, measurements, processing, visualization
- **Phase 2** — real-time plotting, HDF5 storage, YAML config system
- **Phase 3** — GUI, ray-tracing validation, dataset export

## License

MIT. See [LICENSE](LICENSE).
