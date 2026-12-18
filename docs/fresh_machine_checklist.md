# Fresh-machine setup checklist

Use this checklist when preparing another laptop. It is separate from the
unseen-day assessment: a local setup check does not certify future detection
quality.

## Python environment

- Use Python 3.13 and install the packages listed in `requirements.txt` plus
  the report/notebook tools documented in `README.md`.
- Install the notebook kernel named `edgeai_final` if you plan to open and run
  notebook cells.
- Keep `.venv/` local to the machine; it is ignored by Git.
- Verify the frozen model and battery checkpoint files against their manifests
  before connecting to the board.

## Board and services

- Select an ESP32-S3 Dev Module with 16 MB flash, OPI PSRAM and USB CDC on
  boot. The README gives the exact FQBN used for the prepared build.
- Connect the data cable to the UART port and close other serial monitors.
- Check that the battery API can start on port 8001 and the hub on port 8010;
  these are the launcher's defaults because port 8000 is occupied on the
  prepared laptop.
- Run `start_system.py --check` before starting services. It checks local
  hashes only and does not contact the board.
- For a short hardware rehearsal, use `start_system.py --seconds 60 --tag
  rehearsal`. Omit `--seconds` for the full five-minute scene.

## Preserve reproducibility

- Use the frozen settings from `results/frozen_configuration.json`.
- Do not retrain merely to inspect the notebook; training replaces model
  outputs and can invalidate the saved hashes.
- Keep rehearsal captures distinct from the four reported full runs.
- A run is valid only when transport counters pass and every action has a hub
  reply. The project audit checks saved evidence but does not replace the
  live assessment or team review.
