"""
Integration tests for the Automated Pet Feeder laptop backend.

These tests exercise the HTTP boundary used by camera_listener.py and the
dashboard's feed-history integration. Camera hardware is mocked, so the tests
can run without an ESP32, webcam, or Wokwi session.

Run from this directory:
    python -m unittest -v test_integration.py
"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import server


class FakeCamera:
    def __init__(self, opened=True, frame_ok=True):
        self.opened = opened
        self.frame_ok = frame_ok
        self.released = False

    def isOpened(self):
        return self.opened

    def read(self):
        return self.frame_ok, object() if self.frame_ok else None

    def release(self):
        self.released = True


class FeedingApiIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_log_file = server.LOG_FILE
        self.original_photo_dir = server.PHOTO_DIR
        self.original_video_dir = server.VIDEO_DIR

        root = Path(self.temp_dir.name)
        server.LOG_FILE = root / "feeds.json"
        server.PHOTO_DIR = root / "photos"
        server.VIDEO_DIR = root / "videos"
        server.PHOTO_DIR.mkdir()
        server.VIDEO_DIR.mkdir()
        server.recording = False

        self.client = server.app.test_client()

    def tearDown(self):
        server.LOG_FILE = self.original_log_file
        server.PHOTO_DIR = self.original_photo_dir
        server.VIDEO_DIR = self.original_video_dir
        server.recording = False
        self.temp_dir.cleanup()

    @patch.object(server.threading, "Thread")
    @patch.object(server.cv2, "imwrite", return_value=True)
    @patch.object(server, "stamp")
    @patch.object(server, "open_camera")
    def test_feed_request_captures_photo_and_records_history(
        self, open_camera, stamp, imwrite, thread_class
    ):
        camera = FakeCamera()
        open_camera.return_value = camera

        response = self.client.post("/feed")
        body = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["message"], "Feeding recorded")
        self.assertTrue(body["photo"].startswith("photos/feed_"))
        self.assertTrue(body["photo"].endswith(".jpg"))
        self.assertTrue(body["video"].startswith("videos/feed_"))
        self.assertTrue(body["video"].endswith(".mp4"))
        imwrite.assert_called_once()
        thread_class.return_value.start.assert_called_once()

        history_response = self.client.get("/feeds")
        history = history_response.get_json()
        self.assertEqual(history_response.status_code, 200)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["photo"], body["photo"])
        self.assertEqual(history[0]["video"], body["video"])
        self.assertIn("time", history[0])

    @patch.object(server, "open_camera")
    def test_feed_returns_error_when_camera_is_unavailable(self, open_camera):
        camera = FakeCamera(opened=False)
        open_camera.return_value = camera

        response = self.client.post("/feed")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.get_json()["error"], "Camera unavailable")
        self.assertEqual(self.client.get("/feeds").get_json(), [])

    @patch.object(server, "open_camera")
    def test_feed_returns_error_when_frame_capture_fails(self, open_camera):
        camera = FakeCamera(frame_ok=False)
        open_camera.return_value = camera

        response = self.client.post("/feed")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.get_json()["error"], "Capture failed")
        self.assertTrue(camera.released)
        self.assertEqual(self.client.get("/feeds").get_json(), [])

    def test_second_feed_is_rejected_while_video_is_recording(self):
        server.recording = True

        response = self.client.post("/feed")

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            response.get_json()["error"], "Still recording the last feeding"
        )

    def test_feed_history_is_empty_before_first_feeding(self):
        response = self.client.get("/feeds")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [])

    def test_feed_history_returns_saved_entries(self):
        expected = [{
            "time": "2026-12-03 10:00:00",
            "photo": "photos/example.jpg",
            "video": "videos/example.mp4",
        }]
        server.LOG_FILE.write_text(json.dumps(expected), encoding="utf-8")

        response = self.client.get("/feeds")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
