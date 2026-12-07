#!/usr/bin/env python3
"""Live camera stream for the plant Pi.

Run on the Pi:   python3 camera_stream.py
Open on laptop:  http://plantpi.local:8000
Stop with Ctrl+C.

Uses software JPEG encoding (the Pi 5 has no hardware JPEG/H.264 encoder),
which the Pi 5 CPU handles easily. Resolution, frame rate and JPEG quality are
kept low by default so the stream stays light on Wi-Fi.
"""

import io
import socketserver
from http import server
from threading import Condition

from picamera2 import Picamera2
from picamera2.encoders import JpegEncoder
from picamera2.outputs import FileOutput
from libcamera import controls

PORT = 8000
RESOLUTION = (640, 480)    # raise to (1280, 720) once the stream is stable
FRAMERATE = 10             # frames per second; plenty for watching a plant
JPEG_QUALITY = 60          # 1-100; lower = smaller frames = less Wi-Fi load

PAGE = """\
<!doctype html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Plant cam</title>
  <style>
    body { margin: 0; background: #111; color: #ddd; font-family: sans-serif; text-align: center; }
    img  { max-width: 100%; height: auto; margin-top: 1rem; border-radius: 8px; }
  </style>
</head>
<body>
  <h2>Plant cam</h2>
  <img src="stream.mjpg" alt="live camera">
</body>
</html>
"""


class StreamingOutput(io.BufferedIOBase):
    """Holds the latest JPEG frame and wakes up waiting clients."""

    def __init__(self):
        self.frame = None
        self.condition = Condition()

    def write(self, buf):
        with self.condition:
            self.frame = buf
            self.condition.notify_all()


class StreamingHandler(server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            content = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", len(content))
            self.end_headers()
            self.wfile.write(content)
        elif self.path == "/stream.mjpg":
            self.send_response(200)
            self.send_header("Cache-Control", "no-cache, private")
            self.send_header("Pragma", "no-cache")
            self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=FRAME")
            self.end_headers()
            try:
                while True:
                    with output.condition:
                        output.condition.wait()
                        frame = output.frame
                    self.wfile.write(b"--FRAME\r\n")
                    self.send_header("Content-Type", "image/jpeg")
                    self.send_header("Content-Length", len(frame))
                    self.end_headers()
                    self.wfile.write(frame)
                    self.wfile.write(b"\r\n")
            except (BrokenPipeError, ConnectionResetError):
                pass  # browser tab closed
        else:
            self.send_error(404)

    def log_message(self, *args):
        pass  # keep the terminal quiet


class StreamingServer(socketserver.ThreadingMixIn, server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


picam2 = Picamera2()
frame_us = int(1_000_000 / FRAMERATE)   # frame duration in microseconds
picam2.configure(picam2.create_video_configuration(
    main={"size": RESOLUTION},
    controls={"FrameDurationLimits": (frame_us, frame_us)},
))
output = StreamingOutput()
picam2.start_recording(JpegEncoder(q=JPEG_QUALITY), FileOutput(output))
# Camera Module 3 has autofocus: keep refocusing continuously
picam2.set_controls({"AfMode": controls.AfModeEnum.Continuous})

try:
    print(f"Streaming on http://plantpi.local:{PORT}  (Ctrl+C to stop)")
    StreamingServer(("", PORT), StreamingHandler).serve_forever()
except KeyboardInterrupt:
    pass
finally:
    picam2.stop_recording()
