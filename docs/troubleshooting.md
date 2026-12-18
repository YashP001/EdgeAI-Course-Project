# Troubleshooting the local demo

Start with `start_system.py --check`. It verifies frozen model and battery
files without opening a serial port. The launcher also checks service health
before starting the stream.

| Symptom | What to check |
| --- | --- |
| No board port found | Connect the UART data cable, inspect the listed serial ports, then pass `--port COMx` if detection is ambiguous. |
| Board does not answer PING | Close Arduino Serial Monitor and other port users; confirm the uploaded sketch and selected UART port. |
| Battery API health fails | Confirm port 8001 is available and the Team 4 service is serving `app.main:app` from `battery_a1/`. |
| Hub health points to an unexpected A1 URL | Check for an already-running hub; the launcher reuses healthy services and only stops services it starts. |
| Run marked invalid | Read `problems`, `hub_problems`, and summary counters in the saved JSON. Transport loss means the capture should be repeated, not scored. |
| No full run file appears | Check the console and results log; the scene player saves the run JSON at the project root. |

After a successful short rehearsal, inspect `results/system_*/` for service
logs and the separately tagged capture. Keep it distinct from the four frozen
five-minute evaluation runs. Do not treat a health check or rehearsal as an
unseen-day assessment.
