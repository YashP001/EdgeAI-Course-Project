# Energy estimate method

The report's energy figure is a datasheet-based chip proxy, not a current
measurement. `analyse_project.py` uses the ESP32-S3 datasheet's stated 240 MHz
operating current values: 65.9 mA as the polling baseline and 87.9 mA as a
heavier-work proxy, at 3.3 V. It does not claim that the board enters sleep.

For a capture of duration *T*, the calculation is:

`idle energy = 3.3 V × 0.0659 A × T`

`incremental stage energy = stage busy seconds × 3.3 V × (0.0879 − 0.0659) A`

Stage times are taken from the board summary for MFCC, word inference, gesture
inference, rules, and sending. Framing time is the remainder of measured board
busy time after those named stages. Idle energy is counted once; incremental
energy is added for measured active work.

The estimate excludes the USB bridge, regulator losses, LEDs, PSRAM-specific
consumption and laptop energy. It is useful for a clearly bounded comparison,
not a substitute for measuring supply current on the assembled device.
