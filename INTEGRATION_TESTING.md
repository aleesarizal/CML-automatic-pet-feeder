# Integration Testing — Prasuk's Contribution

This folder adds an automated integration test suite for the existing Automated Pet
Feeder project. It does not replace or rewrite the ESP32, camera, server, or dashboard
implementation.

## What is being tested

The tests exercise the laptop backend interface used by the existing project:

1. A `POST /feed` request starts the feeding capture workflow.
2. A successful camera capture returns photo/video paths and creates a timestamped
   entry in the feeding history.
3. `GET /feeds` returns the recorded history.
4. An unavailable camera and a failed frame capture return clear errors and do not
   create a false history entry.
5. A second feeding request is rejected while a video is already being recorded.

The webcam and video-recording thread are mocked in automated tests. This makes the
tests repeatable and avoids requiring a physical webcam or ESP32 for each test run.

## Run the automated tests

Open a terminal in this project folder and run:

```bash
python -m pip install -r requirements.txt
python -m unittest -v test_integration.py
```

A successful run reports all tests as `OK`.

## Manual end-to-end simulation test (Wokwi + laptop)

The automated tests do not replace the real hardware/simulation check. For the
demonstration, use this sequence:

1. Open the project in Wokwi and start the ESP32 simulation.
2. Start the laptop backend in a terminal:

   ```bash
   python server.py
   ```

3. In a second terminal, start the serial listener:

   ```bash
   python camera_listener.py
   ```

4. Connect the Wokwi serial bridge as configured by `wokwi.toml`
   (`rfc2217://localhost:4000`).
5. Press the physical/simulated button once.
6. Confirm the ESP32 performs its existing feeding sequence: warning beep, gate opens,
   gate closes, and `FEED` is printed to the serial output.
7. Confirm the listener receives `FEED` and sends `POST /feed` to the backend.
8. With a working webcam, confirm a timestamped image is saved under `photos/` and a
   15-second video is saved under `videos/`.
9. Open `http://127.0.0.1:5000/feeds` and confirm the new feeding appears in the JSON
   history with its timestamp, photo path, and video path.

## Expected integration flow

```text
Button press
    |
    v
ESP32 input/debounce logic
    |
    v
Existing feed sequence (buzzer + servo + LED)
    |
    v
Serial message: FEED
    |
    v
camera_listener.py
    |
    | HTTP POST /feed
    v
server.py -> webcam photo + 15-second video
    |
    v
feeds.json and GET /feeds history
```

## Test boundary / honest limitations

- Automated tests verify the laptop backend API and its history behaviour using mocked
  camera hardware.
- The full Wokwi serial bridge, actual ESP32 pins, physical button, buzzer, servo, and
  real webcam must be checked in the manual simulation test.
- A camera error is not proof that the ESP32 feeding mechanism failed; it means the
  output-capture stage could not complete.
- The existing project code and pin assignments are intentionally left unchanged by
  this contribution.
