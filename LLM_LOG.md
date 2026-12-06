# Team 4 project assistance log

## 6 December 2026 - before project measurements

The assistant read the complete eight-page brief and README, confirmed Team 4 (EdgeX), archived the instructor kit in reference/ and reused the team's five NumPy/PyTorch quantiser functions from Assignments 3-4. The original data generators, speech pool, scorer and feature recipe are kept unchanged. No examples or rows are removed.

Initial model choices, before project evaluation: QAT8 for words, the kit default, and PTQ8 for gestures, following our measured Assignment 3-4 verdict. This does not assume the new trained model will have identical weights or accuracy. Model changes and thresholds are selected on day 1 only. We will record an explicit freeze before inspecting day 2 results. Day 2 will not be used for tuning.

Predictions before project board timing: both int8 models should fit in internal SRAM together, and SRAM with ESP-NN SIMD should be fast, based on the earlier single-model measurements. MFCC extraction runs 50 times per second and may contribute more total busy time than sparse model inference. Two-bit byte-stored models would not save actual parameter storage. These are hypotheses; they must be checked with project measurements.

Communication compatibility: this laptop's native USB previously failed while COM/UART worked after a WCH driver update. We add the same UART fallback to the new sketch. We also avoid changing Windows serial timeout settings on every text/binary read: the new template does so while a separate sender thread is active, a known failure mechanism in our earlier work. Fixed short OS reads plus logical deadlines preserve framing/CRC checks. These are documented infrastructure adaptations, not detection improvements or invented timing gains.

The final project is not yet claimed complete: no valid full scene, energy measurement, unseen-day success, student viva, new team video or submission is invented. Energy will be an explicitly labelled datasheet-based estimate. Template replies are allowed for full marks and avoid an unnecessary language-model dependency.


## Completed measurements and review — 6 December 2026

The assistant trained the word QAT8 and gesture PTQ8 models using the existing five functions without changing their ASTs. The notebook uses Team 4 data, retains all examples and calibrates on training data. Held-out word accuracy was 62/72; gesture accuracy was 113/120. These are isolated classification results, not stream scores.

Day 1 selected a single change, gesture threshold 0.8 to 0.6, and froze settings and model hashes before opening day 2. Four real-time 300-second board runs completed VALID. Correct actions were 23/36 to 30/36 on day 1, and 26/35 to 30/35 on day 2. False wakes increased from 12 to 36 per streamed hour on day 1 and 24 to 36 on day 2. No retuning followed day 2. All emitted detections and actions matched the corresponding frozen Python twin in order within 2 ms. The real A1 server supplied every decision's estimate; no mock was used. DND and urgent behaviour were also checked with explicit integration fixtures, which are identified separately from captures.

The initial demo models produced a valid but poor 60-second domain-shift run; this was retained rather than presented as the final result. Both trained models fit SRAM. SIMD was faster, as predicted, but the controlled stream comparisons kept C to preserve twin arithmetic. The final day-1 busy share was 15.6%, with MFCCs the largest stage.

Review corrections: the firmware's bytes_out value is formatted before it sends its final summary. Analysis therefore adds that validated frame's reconstructed length and excludes configuration text/physical USB overhead explicitly. An early energy draft was corrected after reading the actual polling loop: WAITI or sleep cannot be claimed. The report uses the official datasheet's 65.9/87.9 mA operating conditions as baseline/heavier-work proxies, not measured current, and identifies PSRAM, bridge, regulator, LEDs and laptop as additional unmeasured consumption. Template times rounded to zero are below the logger resolution, not zero work.

Tooling mistakes were also recorded: an initial relative ZIP path failed before extraction; resolving the working directory fixed it. Unicode diagnostic tables failed under cp1252 and were re-read as ASCII-safe text. The first PDF rendering command targeted a missing temporary folder; creating that folder fixed rendering. None of these failures were counted as hardware outcomes.

The one-command launcher passed a separate 60-second real-board rehearsal, starting its own A1/hub services on alternate ports and cleaning them up afterwards. It did not replace the full evaluation runs. The eight-page PDF was rendered and inspected. The public final-project repository was created only after the user's explicit approval.

Assistance covered implementation, training, board measurements, analysis and report drafting. The team handled physical connections in the shared session and must review, practise, confirm actual contributions and perform the live unseen-day assessment. No personal student learning statement, future viva success or submitted form is fabricated.


## Requirement audit and workspace organisation — 6 December 2026

The user requested a full compliance check and clear folders for every assignment. A before-move inventory hashed 1,365 source/data/model/report files; all hashes were verified after moving them. Assignment 1's linked Git worktree was repaired. The moved local virtual environments had activation paths, console launchers and notebook kernels repaired. Historical measurement logs and compiler paths were preserved. The initial PowerShell move left empty hidden directories behind; a Force move archived that empty shell without deleting project files.

The requirement audit found that board_link.py was marked No edits in the kit. Its original bytes were restored. The exact tested transport implementation now lives in uart_transport.py, imported by the permitted scene-player extension; the Board class arithmetic/protocol is unchanged. This is a packaging correction, not a new performance improvement or retuning. A fresh board rehearsal checks this path. All eleven protected root files now match the kit. The sketch remains exactly as uploaded, including the documented UART/INFO adaptation.

The original scorer reproduced all four full-run score files after normalising JSON tuple/list representation. An initial audit assertion compared in-memory tuples to JSON lists directly; fixing the comparison corrected the checker, not the measured result. All 122 full-run hub replies were independently replayed against the unchanged Team 4 battery checkpoint and DND notification rules. The report now explicitly connects its model choice to the prior two-bit results and records measured laptop send lateness. No models or thresholds were changed.

The user asked the assistant to allocate balanced roles. Those assignments remain clearly labelled review ownership; completed student reviews and actual authorship were not invented. The future unseen-day demo, viva and final submission remain pending.

Final checks after the packaging correction: the separate 60-second run_04_final_validation.json was VALID with real A1 replies; the restored instructor board_link.py also returned INFO successfully. All 290 inventoried data/model/archive files retained their hashes. The frozen models, uploaded sketch and four full report runs were unchanged.
