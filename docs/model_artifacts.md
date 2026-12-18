# Frozen model artifacts

The deployed word and gesture networks are integer models exported from
`project_models.ipynb`. This note summarizes how the saved arrays map onto the
firmware, so reviewers can trace an artifact without rerunning training.

## Inputs and layers

| Model | Input | Dense layers | Output classes |
| --- | --- | --- | --- |
| Word | 49 frames × 13 MFCCs = 637 | 637 → 64 → 32 → 6 | `on`, `off`, `stop`, `go`, `_unknown`, `_silence` |
| Gesture | 100 samples × 6 axes = 600 | 600 → 64 → 32 → 6 | `idle`, `wave`, `circle`, `shake`, `knock`, `tilt` |

Both models use int8 weights and int32 quantized biases. The word network is
QAT8; the gesture network is PTQ8. Input means and standard deviations,
quantization scales and hidden-layer requantization multipliers are part of
each exported model. They are not independent runtime tuning knobs.

## Artifact path

1. The notebook trains/evaluates models and records the day-1 settings choice.
2. `export_model.py` writes the model arrays and firmware header.
3. `model_word.npz` and `model_gesture.npz` are the frozen Python artifacts.
4. `doorbell_system/word_model.h` and `gesture_model.h` contain the arrays used
   by the uploaded sketch.
5. `results/frozen_configuration.json` records the expected NPZ hashes and
   final settings; `results/uploaded_firmware_sha256.json` records the sketch
   source hashes.

The board uses the C integer kernel with both model copies in internal SRAM
for the reported stream comparisons. The alternative ESP-NN kernels and flash,
SRAM and PSRAM placements were benchmarked separately. Changing a model or
header invalidates the corresponding frozen hash and requires a deliberate
new evaluation before describing results as comparable.
