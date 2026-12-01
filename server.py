# server.py - runs on the laptop (Flask + OpenCV)
# POST /feed  -> takes a photo, then records a 15 s video
# GET  /feeds -> list of all feedings (for Prasuk's dashboard)

import json
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import cv2
from flask import Flask, jsonify

app = Flask(__name__)

BASE_DIR = Path(__file__).parent
PHOTO_DIR = BASE_DIR / "photos"
VIDEO_DIR = BASE_DIR / "videos"
LOG_FILE = BASE_DIR / "feeds.json"
PHOTO_DIR.mkdir(exist_ok=True)
VIDEO_DIR.mkdir(exist_ok=True)

VIDEO_SECONDS = 15
VIDEO_FPS = 20

recording = False          # True while a video is being recorded


def load_feeds():
    if LOG_FILE.exists():
        return json.loads(LOG_FILE.read_text())
    return []


def add_feed(entry):
    feeds = load_feeds()
    feeds.append(entry)
    LOG_FILE.write_text(json.dumps(feeds, indent=2))


def open_camera():
    # CAP_DSHOW only exists on Windows
    if sys.platform == "win32":
        return cv2.VideoCapture(0, cv2.CAP_DSHOW)
    return cv2.VideoCapture(0)


def stamp(frame):
    """Write the current date and time on the picture."""
    text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.8, (0, 0, 0), 4)          # black outline
    cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.8, (255, 255, 255), 2)    # white text


def record_video(camera, path):
    """Runs in its own thread so the server can answer straight away."""
    global recording
    try:
        width = int(camera.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
        out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"),
                              VIDEO_FPS, (width, height))

        interval = 1 / VIDEO_FPS
        next_time = time.time()
        end_time = next_time + VIDEO_SECONDS

        while time.time() < end_time:
            ok, frame = camera.read()
            if not ok:
                break
            stamp(frame)
            out.write(frame)

            # wait so we write exactly VIDEO_FPS frames per second
            next_time += interval
            delay = next_time - time.time()
            if delay > 0:
                time.sleep(delay)

        out.release()
        print("Video saved:", path.name)
    finally:
        camera.release()
        recording = False


@app.post("/feed")
def feed():
    global recording

    if recording:
        return jsonify(error="Still recording the last feeding"), 409

    print("Feeding! Capturing photo and video...")
    camera = open_camera()

    if not camera.isOpened():
        return jsonify(error="Camera unavailable"), 500

    success, frame = camera.read()
    if not success:
        camera.release()
        return jsonify(error="Capture failed"), 500

    now = datetime.now()
    name = now.strftime("feed_%Y-%m-%d_%H-%M-%S")
    photo_name = name + ".jpg"
    video_name = name + ".mp4"

    stamp(frame)
    if not cv2.imwrite(str(PHOTO_DIR / photo_name), frame):
        camera.release()
        return jsonify(error="Save failed"), 500
    print("Photo saved:", photo_name)

    # The thread releases the camera when the video is finished
    recording = True
    threading.Thread(target=record_video,
                     args=(camera, VIDEO_DIR / video_name),
                     daemon=True).start()

    entry = {
        "time": now.strftime("%Y-%m-%d %H:%M:%S"),
        "photo": "photos/" + photo_name,
        "video": "videos/" + video_name,
    }
    add_feed(entry)
    return jsonify(message="Feeding recorded", **entry)


@app.get("/feeds")
def feeds():
    return jsonify(load_feeds())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
