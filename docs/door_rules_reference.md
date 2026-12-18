# Door rules reference

The board converts model detections into actions in `doorbell_system/door_logic.h`.
This table describes the current frozen behavior; detector settings are supplied
at run start and are recorded in each capture.

| Detection | Door state | Action | State change |
| --- | --- | --- | --- |
| Wave or knock | Any | `visitor` | Opens or refreshes the six-second command window |
| `go` | Awake | `ring` | Closes the command window |
| `on` or circle | Awake | `message` | Closes the command window |
| `off` or `stop` | Awake | `cancel` | Closes the command window |
| Shake | Awake | `urgent` | Closes the command window |
| Tilt | Any | `dnd` | Hub toggles do-not-disturb |
| Any other word or gesture | Any | No action | No change |

Word classes `_unknown` and `_silence`, plus gesture class `idle`, cannot pass
the detector. A model output must also pass its confidence threshold, repeat
for the configured number of consecutive model runs, and satisfy its cooldown.
The recorded final change lowers `gest_thr` from 0.8 to 0.6; the other frozen
settings are listed in `results/frozen_configuration.json`.

The wake window is board-side state. DND is hub-side state: while enabled,
ring and message events are recorded as held, but urgent events still notify.
