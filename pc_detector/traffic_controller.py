"""
Traffic Controller - PC Side
-----------------------------
Fetches JPEG frames from an ESP32-CAM over HTTP, runs YOLOv8 vehicle
detection on each frame, and sends a command to the ESP32 LED controller
over serial whenever the vehicle count crosses a configurable threshold.

Usage:
    python traffic_controller.py
"""

import time
import logging

import cv2
import numpy as np
import requests
from ultralytics import YOLO

# =========================== CONFIGURATION ===========================
ESP32_CAM_IP = "http://192.168.1.100:81"   # Change to your camera's IP
SNAPSHOT_ENDPOINT = f"{ESP32_CAM_IP}/cam-hi.jpg"

VEHICLE_THRESHOLD = 50          # vehicle count that triggers extended green
POLL_INTERVAL = 0.3             # seconds between detection cycles
REQUEST_TIMEOUT = 2.0           # seconds to wait for a camera response

# COCO class IDs for vehicles: car, motorcycle, bus, truck
VEHICLE_CLASSES = {2, 3, 5, 7}

SHOW_PREVIEW = False            # set True to display a live annotated window

# Serial connection to the LED controller.
# Set ENABLE_SERIAL = True and fill in SERIAL_PORT once your hardware is wired up.
ENABLE_SERIAL = False
SERIAL_PORT = "COM3"            # Windows example; Linux/macOS e.g. "/dev/ttyUSB0"
BAUD_RATE = 115200
# =======================================================================

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("traffic_controller")


def init_serial():
    if not ENABLE_SERIAL:
        return None
    import serial
    conn = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)  # allow the board to reset after the connection opens
    log.info("Serial connection established on %s", SERIAL_PORT)
    return conn


def fetch_frame():
    """Fetch a single JPEG frame from the ESP32-CAM and decode it."""
    response = requests.get(SNAPSHOT_ENDPOINT, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    img_array = np.frombuffer(response.content, dtype=np.uint8)
    frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("Failed to decode frame from camera response")
    return frame


def count_vehicles(model, frame):
    """Run YOLOv8 inference and count detections matching vehicle classes."""
    results = model(frame, verbose=False)
    count = 0
    boxes = results[0].boxes
    if boxes is not None:
        for cls_tensor in boxes.cls:
            if int(cls_tensor) in VEHICLE_CLASSES:
                count += 1
    return count, results[0]


def send_command(serial_conn, vehicle_count):
    """Choose and send the appropriate traffic light command."""
    if vehicle_count > VEHICLE_THRESHOLD:
        command = "GREEN_LONG\n"
        log.info("Vehicle count %d exceeds threshold (%d) -> GREEN_LONG",
                  vehicle_count, VEHICLE_THRESHOLD)
    else:
        command = "NORMAL\n"
        log.info("Vehicle count %d -> NORMAL cycle", vehicle_count)

    if serial_conn is not None:
        serial_conn.write(command.encode())


def main():
    log.info("Loading YOLOv8 model...")
    model = YOLO("yolov8n.pt")
    log.info("Model loaded. Connecting to camera at %s", SNAPSHOT_ENDPOINT)

    serial_conn = init_serial()

    try:
        while True:
            try:
                frame = fetch_frame()
                vehicle_count, result = count_vehicles(model, frame)
                send_command(serial_conn, vehicle_count)

                if SHOW_PREVIEW:
                    annotated = result.plot()
                    cv2.putText(annotated, f"Vehicles: {vehicle_count}", (10, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    cv2.imshow("Traffic Monitor", annotated)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break

            except requests.RequestException as exc:
                log.warning("Camera request failed: %s", exc)
            except Exception as exc:  # keep the loop alive on unexpected errors
                log.error("Unexpected error: %s", exc)

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        log.info("Stopping (keyboard interrupt).")
    finally:
        if SHOW_PREVIEW:
            cv2.destroyAllWindows()
        if serial_conn is not None:
            serial_conn.close()


if __name__ == "__main__":
    main()
