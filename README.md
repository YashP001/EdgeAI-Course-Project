# The Complete Smart Doorbell — Team 4, EdgeX

This is our final Edge AI course project. It brings the battery predictor, audio features, quantised models and gesture rules from the earlier assignments into one working ESP32-S3 system.

**Team:** Swayam Goyal, Yash Bhalotia, Yash Purwar and Priyanshi Gupta. The team number and names match `TEAMS.csv`.

The laptop plays a synthetic day at the door: 16 kHz int16 audio and 50 Hz, six-axis motion. The board calculates MFCCs, runs both models and decides whether to wake, ring, take a message, cancel, raise an urgent alert or toggle do-not-disturb. The laptop hub then calls our real Team 4 Assignment 1 battery model and produces a short template reply. No microphone or motion sensor is needed for this project.

## Run the doorbell

On the prepared laptop, connect one data cable to the board's **COM/UART** port. Close Arduino Serial Monitor and any other program using that port. The final sketch is already uploaded.

```powershell
cd 'E:\Edgeainew\FinalProject\edge_ai_project'
.\.venv\Scripts\python.exe start_system.py --check
.\.venv\Scripts\python.exe start_system.py --day 1
```

For the assessment, replace `1` with the instructor's unseen day number. The launcher verifies the frozen models, generates the scene if needed, starts the real battery API and hub, and streams the full five minutes at real time. It does not train or change the thresholds. It detects a single CH343 port automatically; add `--port COM5` if you need to choose one.

The battery API uses `http://127.0.0.1:8001`; the hub uses `http://127.0.0.1:8010`. Port 8000 is already used by Docker/WSL on this laptop. Matching running services are reused, and the launcher shuts down only services it started. An optional `--seconds 60 --tag rehearsal` makes a short practice run; omit it for the full assessed day. A valid 60-second launcher rehearsal is saved separately from the four reported experiments.

## What is running

| Part | Choice |
| --- | --- |
| Word model | QAT8, 637 → 64 → 32 → 6; 43,416 parameter bytes |
| Gesture model | PTQ8, 600 → 64 → 32 → 6; 41,048 parameter bytes |
| Runtime | Both weight copies in internal SRAM, C kernel |
| Word features | 49 × 13 MFCCs, computed on the board |
| Motion window | 100 × 6 readings |
| Owner reply | Offline templates; DND holds ring/message notifications, urgent passes through |
| Battery | Original Team 4 A1 checkpoint, copied unchanged into `battery_a1/` |

Our five quantiser functions are reused exactly from Assignments 3–4. SIMD was faster in the hardware benchmarks, but we kept C for the frozen stream evaluation because its arithmetic matches the Python twin. Both models together keep up with the stream.

The earlier gesture experiment favoured 8-bit PTQ: 111/120 correct, compared with 46/120 for PTQ2 and 75/120 for QAT2. The two-bit exports still occupied one byte per weight. That supports keeping 8-bit precision here. The new word model uses QAT8 and passed its held-out checks; we do not claim it beats an unmeasured word PTQ8 alternative.

Wave/knock opens a six-second wake window. While awake, go rings, on/circle requests a message, stop/off cancels and shake raises an urgent alert. One command closes the window. Tilt toggles DND. Unknown words, silence and words heard while asleep do nothing.

## What the measurements show

Each row below is a valid, real-time, 300-second board run with the real battery hub. Every sample arrived; CRC, sequence and event counts passed. The report also gives separate word and gesture scores, delays and full cost tables.

| Day | Settings | Correct actions | Recall | Precision | False wakes / streamed hour |
| --- | --- | --- | --- | --- | --- |
| 1 | Baseline | 23/36 | 0.639 | 0.885 | 12 |
| 1 | Final | 30/36 | 0.833 | 0.857 | 36 |
| 2 | Baseline | 26/35 | 0.743 | 0.929 | 24 |
| 2 | Final | 30/35 | 0.857 | 0.909 | 36 |

The one deliberate improvement was lowering the gesture confidence threshold from **0.8 to 0.6**. It was selected on day 1 and frozen, together with model hashes, before day 2 was opened. All other settings and the runtime stayed the same. It caught more real visitors and commands, but also caused more false wakeups. The per-hour figures describe streamed time, not a prediction of a real household's daily rate.

Held-out classification was 62/72 for words (86.1%) and 113/120 for gestures (94.2%). These numbers describe isolated examples; stream scores also include window alignment, gating, cooldowns and door rules. No data rows or examples were removed.

The final day-1 board was busy for about 46.9 seconds of the 300-second stream (15.6%). MFCCs were the largest measured stage. Energy in the report is an explicitly labelled **datasheet-based chip proxy**, about 68.6 J per streamed day, not measured USB power. It counts an idle baseline once and adds incremental busy-stage energy. It does not claim the board sleeps. See the report for assumptions and exclusions.

## Where to look

- [Eight-page report](output/pdf/team_04_complete_smart_doorbell_report.pdf): architecture, cost and energy, both-day evaluation, errors, responsible AI, assistance log and team review ownership.
- `project_models.ipynb`: training, the five quantiser functions, checks, day-1 selection, freeze, day-2 twin evaluation and saved board-result plots. Code cells have outputs.
- `model_word.npz`, `model_gesture.npz`: the two frozen models.
- `doorbell_system/`: the sketch and model headers as uploaded.
- `hub/`, `battery_a1/`: the owner hub and unchanged A1 inference snapshot, with its source manifest.
- `run_04_frozen_*.json`, `run_04_day2_frozen_*.json`: the four full board captures; matching `_score.json` files contain the scores.
- `board_check.json`: flash/SRAM/PSRAM and C/ANSI/SIMD timings for both models.
- `results/`: raw console logs, frozen settings/hashes, analysis and submission audit.
- `board_link.py` is the untouched instructor transport. `uart_transport.py` keeps the fixed-read Windows workaround used by the extended scene player; CRC and loss checks are retained.
- `LLM_LOG.md`: what the assistant did, what failed and what was corrected.
- `REQUIREMENTS_CHECK.md`: requirement-by-requirement validation, documented template adaptations and the human tasks still pending.
- `reference/`: the original instructor kit and its hashes. The original README is preserved there.

## Reproduce or rebuild

The prepared environment uses Python 3.13, the original pinned packages and Arduino ESP32 core 3.3.5. The kit was tested on core 3.3.3; both are 3.x. `requirements-actual.txt` records the installed Python environment; PyTorch is the CPU build from its official wheel index. A new machine can install it with:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install nbclient nbformat ipykernel reportlab pypdf psutil pillow
.\.venv\Scripts\python.exe -m ipykernel install --prefix .venv --name edgeai_final
```

For a board rebuild, use the ESP32-S3 Dev Module with 16 MB flash, 8 MB OPI PSRAM, USB CDC on boot enabled and hardware CDC mode. The exact FQBN is `esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,PSRAM=opi,FlashSize=16M`. Build/upload logs are in `results/`. Native USB and UART are both supported by the sketch; our reported runs used UART.

Do not rerun training just to view the notebook or demonstrate the system: that would replace the frozen models. `run_evaluation.py` repeats all four full board experiments with the real services running. `analyse_project.py` and `build_project_report.py` regenerate the analysis/report; compiler-symbol analysis needs the local Arduino build ELF. `execute_notebook.py --report-only` refreshes only the independent measured-results cell.

## Before 19 December

The implementation and saved experiments are ready. Every member still needs to review the code, explain the complete path from samples to reply and confirm their actual contribution. The equal ownership split in the report is a review plan, not a claim that each person independently wrote assistant-generated code. The unseen-day live demo, viva and final submission happen on 19 December 2026; no future result or form submission is claimed here.

The local workspace was reorganised on 6 December. Use the path above; old paths inside raw logs and compiler source-location records describe where the original measurements ran and have been preserved.
