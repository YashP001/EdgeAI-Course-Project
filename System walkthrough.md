System Walkthrough: From Samples to Reply

Team 4 · EdgeX · Complete Smart Doorbell

This guide follows one moment at the door through the whole system, from the laptop stream to the owner's reply. It is meant as a quick study sheet before the live demo and viva. For results, setup and file locations, see README.md. For the compliance check, see REQUIREMENTS_CHECK.md.

1. The big picture

  Laptop (play_scene.py)          ESP32-S3 board (doorbell_system.ino)          Laptop hub (hub/)
 ──────────────────────          ────────────────────────────────────          ─────────────────
 16 kHz audio  ─┐                ┌─> MFCC features ─> Word model ─┐
                ├── UART/CRC ──> │                                ├─> Detectors ─> Door rules ──> action
 50 Hz motion  ─┘                └─> 100×6 window ─> Gesture model┘                                │
                                                                                                    ▼
                                                                  Battery model (A1) + template reply
																  
The laptop only plays the scene. Every feature, prediction and door decision is made on the board.

2. Step by step

Step 1: Streaming the scene

• door_scene.py builds a synthetic five-minute "day at the door" from the team's speech pool and motion generator.
• play_scene.py sends it to the board in real time over the COM/UART port.
• Every packet has a sequence number and CRC, so any dropped or corrupted data would show up in the run file.

Step 2: Audio becomes MFCCs (on the board)

• Raw 16 kHz int16 audio is cut into short overlapping frames. One feature frame covers 20 ms.
• features.h turns each frame into a mel spectrum and then into 13 MFCCs using a DCT.
• The word model looks at the last 49 frames × 13 MFCCs, which gives the 637 inputs.
• MFCCs were the largest measured busy stage on the board, more than the neural networks.

Step 3: Motion becomes a window

• Six-axis motion arrives at 50 Hz, so one sample covers 20 ms.
• The gesture model sees the last 100 samples × 6 axes, about 2 seconds, which gives the 600 inputs.

Step 4: Two tiny neural networks

	Word model	Gesture model
Layers	637 → 64 → 32 → 6	600 → 64 → 32 → 6
Quantisation	QAT8 (trained with quantisation)	PTQ8 (quantised after training)
Weights / biases	int8 / int32	int8 / int32
Runs every	10 feature frames (200 ms)	10 motion samples (200 ms)
• Both models live together in internal SRAM and run with a plain C kernel (mlp.h).
• SIMD was faster in benchmarks. C was kept because its arithmetic matches the Python twin exactly.

Step 5: Detectors turn probabilities into events

A model output becomes a real "word" or "gesture" event only when it passes three checks in door_logic.h:

1. Sure enough: the top softmax probability is at least the threshold (thr).
2. Consistent: the same class wins need runs in a row (2 here).
3. Not too soon: at least cool seconds have passed since the last event (1 s for words, 2 s for gestures).

Unknown, silence and idle classes are never events.

Step 6: Door rules decide the action

Trigger	Action
Wave or knock	Wake for 6 s ("visitor")
"go" while awake	Ring
"on" or circle while awake	Request a message
"stop" or "off" while awake	Cancel
Shake while awake	Urgent alert
Tilt	Toggle do-not-disturb

One command closes the wake window. Words heard while the door is asleep are ignored.

Step 7: The hub replies to the owner

• The board reports each action to the hub (hub/app.py).
• The hub asks the real Assignment 1 battery model for its estimate. It runs on its own API at port 8001.
• hub/reply.py builds a short offline template reply.
• Do-not-disturb rule: ring and message notifications are held while DND is on, but urgent alerts still go through.

3. The one tuning change

Setting	Baseline	Final
gest_thr (gesture confidence)	0.80	0.60
• It was chosen on day 1 only. Settings and model hashes were then frozen before day 2 was opened.
• The trade-off: more real visitors and commands were caught, but false wake-ups also went up.
• Every setting can be changed live with SET name=value without re-uploading the sketch. The frozen runs did not do this.

4. Why the twin matters

doorbell_twin.py runs the same detector and door logic on the laptop. In all four full board runs, every event and action the board emitted matched the twin, in order, within 2 ms. This shows the board did what the design says it should do.

5. Quick viva answers

• Why 8-bit and not 2-bit? In Assignments 3–4, the 2-bit exports still stored one byte per weight, so they saved no memory and lost accuracy. Gestures scored 111/120 with PTQ8, 75/120 with QAT2 and 46/120 with PTQ2.
• Why is held-out accuracy higher than stream accuracy? Held-out tests use clean, isolated clips. The stream adds window alignment, gating, cooldowns and door rules.
• Is the energy figure measured? No. About 68.6 J per streamed day is a datasheet-based estimate, not a USB power measurement.
• Does the board sleep? No. The loop keeps polling, so no sleep is claimed.
• What would we improve next? Reduce false wakes by tuning gest_need or gest_cool. We could also try SIMD once the twin can match its arithmetic.

Part of the Team 4 EdgeX Edge AI course project.
