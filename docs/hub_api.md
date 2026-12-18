# Laptop hub API

The hub in `hub/app.py` accepts actions from the scene player and returns an
owner-facing template plus an estimate from the Team 4 Assignment 1 battery
service. The launcher sets the battery API to port 8001 and the hub to 8010.

| Method and path | Purpose |
| --- | --- |
| `GET /health` | Reports hub status and configured battery source |
| `POST /start` | Resets scene state; accepts `team`, `status` and `seconds` |
| `POST /event` | Handles an action with `t`, `action` and `cause`; returns reply, battery estimate, DND state and timings |
| `GET /log` | Returns current visitor count, action counts, DND/held state and event log |

The hub validates start and event bodies before changing its state. Start
requests require a positive team number, numeric battery-status fields and a
duration from greater than zero through 300 seconds. Event requests require a
nonnegative timestamp, a recognized action, and a nonempty cause of at most
64 characters. Invalid bodies receive FastAPI's `422` response and do not
increment visitor or action counts. Additional event metadata such as team,
sequence and host timing is retained in the event log.

The battery service follows the Assignment 1 contract: the hub posts battery
voltage, temperature, rings per day, Wi-Fi RSSI and age in months to
`/predict`, then uses `days_left`. `POST /start` calls it with zero visitors;
each `visitor` action increments the count used for subsequent estimates.

`A1_MOCK=1` selects a debug stand-in and is not suitable for reported runs.
`HUB_LM=none` selects the deterministic offline templates used by the saved
captures. DND holds ring and message notifications while keeping the action
in the log; urgent actions continue through.
