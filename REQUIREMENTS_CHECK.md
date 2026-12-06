# Final-project requirements check

Team 4 - EdgeX. Checked 6 December 2026 without retraining or changing frozen settings.

**Verdict:** the technical evidence passes below. Protected root source/data files match the kit, including the restored transport file. The full assessment remains pending; see the human requirements below.

| Requirement | Result | Evidence |
| --- | --- | --- |
| Correct team and original data | PASS | Team 4 / EdgeX; four names match TEAMS.csv. Eleven protected source/data hashes pass. |
| Own quantiser and notebook outputs | PASS | Five function AST hashes match Assignments 3-4. Every notebook code cell executed without error. |
| Day-1-only improvement and freeze | PASS | Only gest_thr changes, 0.8 to 0.6. Notebook selection/freeze precedes day-2 evaluation; model hashes match. |
| Two quantised models | PASS | Word QAT8 and gesture PTQ8 have correct inputs, int8 weights, int32 biases and positive scales. |
| Placement and kernels | PASS | All 18 model/place/kernel combinations have warm/cold measurements. Report explains SRAM/C choice. |
| Four full valid runs and twin agreement | PASS | All samples, 30001 packets and 14999 feature frames per run. No CRC, sequence, output-frame or resync loss. All emitted events/actions match the twin within 2 ms. |
| Door rules, DND and real battery replies | PASS | 122 saved replies replayed independently: correct visitor count, DND notification rule and real A1 checkpoint prediction. No mock or missing reply. |
| Evaluation and cost arithmetic | PASS | Original scorer reproduces all four saved scores. Byte counts and idle-once energy arithmetic agree with analysis. |
| Eight-page report | PASS | System/rules, model choice, complete cost table, energy/battery reasoning, four evaluations, improvement, three errors, four responsible-AI answers and LLM assistance are present. Contribution completion remains unconfirmed. |
| Reorganised-path hardware rehearsal | PASS | A separate 60-second real-board run passed using the unchanged compatibility class in uart_transport.py, with real A1 replies. The restored original board_link.py also returned INFO. Full evaluation runs remain separate. |
| Public GitHub deliverables | PASS | Anonymous GitHub access succeeds; all required code/model/notebook/run/benchmark files and PDF are published. |

## Documented adaptations

- All eleven protected root source/data files, including board_link.py, match the kit exactly. The permitted play_scene.py extension imports a separate uart_transport.py helper with the already-tested Windows fixed-read workaround; protocol and CRC/loss checks are unchanged.
- The sketch adds USB/UART selection and memory-size INFO fields; inference/rule maths is retained. Its source/build correspondence was audited.
- Core 3.3.5 is within the permitted 3.x family. Hub port 8010 replaces occupied port 8000. Templates are explicitly allowed. Energy is a datasheet estimate, not measured current.

## Still required

- Each member must complete their assigned review, confirm actual contributions and explain the whole system. Assigned roles do not prove completed review or independent authorship.
- Perform the instructor-provided unseen-day live run and viva on 19 December 2026. Future detection quality cannot be certified in advance.
- Submit the PDF and public GitHub link through the announced submission process.

## Recheck

Run `.\.venv\Scripts\python.exe validate_requirements.py --online` in this project folder. This checks saved evidence; it does not replace the future live assessment.
