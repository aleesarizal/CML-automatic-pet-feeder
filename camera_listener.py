# camera_listener.py - runs on the laptop
# Reads what the ESP32 prints. When it hears FEED, it asks the server
# to take the photo and video.

import serial
import requests

SERIAL_URL = "rfc2217://localhost:4000"
CAMERA_URL = "http://127.0.0.1:5000/feed"

print("Connecting to Wokwi ESP32...")

with serial.serial_for_url(SERIAL_URL, baudrate=115200, timeout=1) as esp:

    print("Connected!")
    print("Waiting for feedings...")

    while True:
        message = esp.readline().decode("utf-8", errors="replace").strip()

        if message == "FEED":
            print("Feeding done! Starting camera...")

            try:
                response = requests.post(CAMERA_URL, timeout=15)
                response.raise_for_status()

                result = response.json()
                print("Photo saved:", result["photo"])
                print("Video recording:", result["video"])

            except requests.RequestException as error:
                print("Camera request failed:", error)
