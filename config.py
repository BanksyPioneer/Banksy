"""Camera configuration.

Update these settings to match your camera setup.
Most Dahua/Hikvision cameras use RTSP on port 554.
"""

# Camera network settings (from your device)
CAMERA_IP = "192.168.1.151"
CAMERA_HTTP_PORT = 80
CAMERA_RTSP_PORT = 554

# Default credentials - UPDATE THESE to match your camera
CAMERA_USERNAME = "admin"
CAMERA_PASSWORD = "admin"

# RTSP stream URLs - common patterns for Dahua cameras
# Main stream (high quality)
RTSP_MAIN_STREAM = f"rtsp://{CAMERA_USERNAME}:{CAMERA_PASSWORD}@{CAMERA_IP}:{CAMERA_RTSP_PORT}/cam/realmonitor?channel=1&subtype=0"
# Sub stream (lower quality, less bandwidth)
RTSP_SUB_STREAM = f"rtsp://{CAMERA_USERNAME}:{CAMERA_PASSWORD}@{CAMERA_IP}:{CAMERA_RTSP_PORT}/cam/realmonitor?channel=1&subtype=1"

# Alternative RTSP URLs (try these if the above don't work)
# Hikvision style:
# RTSP_MAIN_STREAM = f"rtsp://{CAMERA_USERNAME}:{CAMERA_PASSWORD}@{CAMERA_IP}:{CAMERA_RTSP_PORT}/Streaming/Channels/101"
# Generic:
# RTSP_MAIN_STREAM = f"rtsp://{CAMERA_USERNAME}:{CAMERA_PASSWORD}@{CAMERA_IP}:{CAMERA_RTSP_PORT}/stream1"

# Camera channels - add more entries for multi-channel DVR/NVR
CAMERAS = [
    {
        "id": 1,
        "name": "Camera 1 - Main",
        "rtsp_url": RTSP_MAIN_STREAM,
    },
    {
        "id": 2,
        "name": "Camera 1 - Sub",
        "rtsp_url": RTSP_SUB_STREAM,
    },
]

# Flask settings
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
