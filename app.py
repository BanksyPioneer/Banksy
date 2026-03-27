"""Camera Dashboard - Web application to view IP camera feeds."""

import threading
import time

import cv2
from flask import Flask, Response, jsonify, render_template

from config import CAMERAS, FLASK_HOST, FLASK_PORT

app = Flask(__name__)


class CameraStream:
    """Manages an RTSP camera stream with automatic reconnection."""

    def __init__(self, camera_config):
        self.camera_id = camera_config["id"]
        self.name = camera_config["name"]
        self.rtsp_url = camera_config["rtsp_url"]
        self.frame = None
        self.lock = threading.Lock()
        self.running = False
        self.connected = False
        self.error = None

    def start(self):
        self.running = True
        thread = threading.Thread(target=self._capture_loop, daemon=True)
        thread.start()

    def stop(self):
        self.running = False

    def _capture_loop(self):
        while self.running:
            cap = cv2.VideoCapture(self.rtsp_url)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

            if not cap.isOpened():
                self.connected = False
                self.error = f"Cannot connect to {self.rtsp_url}"
                print(f"[Camera {self.camera_id}] {self.error}")
                cap.release()
                time.sleep(5)
                continue

            self.connected = True
            self.error = None
            print(f"[Camera {self.camera_id}] Connected: {self.name}")

            while self.running:
                ret, frame = cap.read()
                if not ret:
                    self.connected = False
                    self.error = "Lost connection, reconnecting..."
                    print(f"[Camera {self.camera_id}] {self.error}")
                    break

                with self.lock:
                    self.frame = frame

            cap.release()
            if self.running:
                time.sleep(2)

    def get_frame_jpeg(self):
        with self.lock:
            if self.frame is None:
                return None
            ret, jpeg = cv2.imencode(".jpg", self.frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if not ret:
                return None
            return jpeg.tobytes()


# Initialize camera streams
streams = {}
for cam_config in CAMERAS:
    stream = CameraStream(cam_config)
    streams[cam_config["id"]] = stream
    stream.start()


def generate_mjpeg(camera_id):
    """Generate MJPEG stream for a camera."""
    stream = streams.get(camera_id)
    if not stream:
        return

    while True:
        jpeg = stream.get_frame_jpeg()
        if jpeg:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + jpeg + b"\r\n"
            )
        else:
            time.sleep(0.1)


@app.route("/")
def index():
    return render_template("dashboard.html", cameras=CAMERAS)


@app.route("/video_feed/<int:camera_id>")
def video_feed(camera_id):
    return Response(
        generate_mjpeg(camera_id),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )


@app.route("/api/status")
def api_status():
    statuses = []
    for cam_id, stream in streams.items():
        statuses.append({
            "id": cam_id,
            "name": stream.name,
            "connected": stream.connected,
            "error": stream.error,
        })
    return jsonify(statuses)


if __name__ == "__main__":
    print(f"Camera Dashboard starting on http://{FLASK_HOST}:{FLASK_PORT}")
    print(f"Monitoring {len(CAMERAS)} camera stream(s)")
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=False, threaded=True)
