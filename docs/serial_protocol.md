# Serial stream protocol

This note describes the byte stream shared by `play_scene.py` and the ESP32-S3
firmware. It is a reference for diagnosing transport problems; it does not
change the protocol.

## Frame layout

All integer fields are little-endian. The CRC is the standard reflected
CRC-32 used by Python's `zlib.crc32`, calculated over the type, sequence,
length and payload (the two-byte sync marker is excluded).

| Offset | Size | Meaning |
| --- | ---: | --- |
| 0 | 2 | Sync bytes `A5 5A` from laptop or `B5 5B` from board |
| 2 | 1 | Frame type |
| 3 | 4 | Sequence number |
| 7 | 2 | Payload length in bytes |
| 9 | variable | Payload |
| 9 + length | 4 | CRC-32 |

Laptop frames use `A` for audio, `M` for motion and `E` to end the stream.
Audio payloads contain signed 16-bit samples at 16 kHz. Each motion sample is
six signed 16-bit values. Board frames use `V` for a detected model class,
`C` for a door action and `S` for the final text summary.

Sequence numbers increment for each input frame, including the end frame.
The board counts gaps as missing frames. The laptop reader checks the board
frame sync, length, type and CRC, resynchronizes after junk bytes and records
corrupt frames. A valid measured run should have no missing input frames,
corrupt frames or output resynchronizations.

## Timing and samples

The scene player sends 320 audio samples and one motion sample every 20 ms.
That is 4,800,000 audio samples and 15,000 motion samples in a 300-second run.
The end frame is followed by a board summary; the player waits for that
summary before scoring and saving the run.

Useful places to inspect are `uart_transport.py` for host framing and reads,
`doorbell_system/doorbell_system.ino` for board framing and counters, and
`play_scene.py` for validation and saved run fields.
