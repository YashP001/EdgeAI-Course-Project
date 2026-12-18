# Team review guide

Use this guide for a code walkthrough and viva practice. Each member should
review the implementation and describe their actual contribution in their own
words; the planned role split in the report does not establish that review or
authorship has happened.

## Walk the data path

1. Follow scene creation and streaming in `door_scene.py` and `play_scene.py`.
2. Explain UART frames, CRC and sequence checks in `uart_transport.py`.
3. Trace audio through `features.h` and the word model; trace six-axis motion
   through the gesture window and model.
4. Explain confidence, consecutive detections and cooldowns in
   `door_logic.h`, then map detections to door actions.
5. Follow the action into `hub/app.py`, the unchanged A1 model endpoint and
   the offline template in `hub/reply.py`.

## Explain the evidence

- Describe the difference between isolated held-out accuracy and a scored
  stream action.
- Explain why the day-1 gesture threshold change raised both recall and false
  wakes, and why the setting was frozen before day 2.
- Point out that C/SRAM was selected for stream comparisons to preserve twin
  arithmetic and avoid external weight reads, even though SIMD benchmarked
  faster.
- State the limits of the energy proxy and false-wakes-per-streamed-hour
  measure.
- Identify the unseen-day run, viva and individual contribution review as
  pending until actually completed.
