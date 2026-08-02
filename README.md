# Smart Traffic Light Controller with ESP32-CAM and YOLOv8

An AI-driven traffic light system that dynamically adjusts green-light duration
based on real-time vehicle count. When the camera detects heavy traffic, the
system automatically extends the green-light phase to ease congestion.

## Overview

Traditional traffic lights run on fixed timers regardless of actual road
conditions, which often causes unnecessary congestion during peak hours and
wasted green time during quiet periods. This project uses a low-cost ESP32-CAM
module to stream live video, a YOLOv8 object detection model running on a PC
to count vehicles in the frame, and a second ESP32 board to physically drive
the traffic light LEDs. When the vehicle count crosses a configurable
threshold, the green phase is automatically extended.

## Features

- Real-time vehicle detection using YOLOv8 (trained on the COCO dataset)
- Wi-Fi video streaming from an ESP32-CAM module
- PC-based Python script for inference, counting, and decision-making
- Independent ESP32 LED controller that executes the traffic light sequence
- Configurable vehicle-count threshold and green-light extension duration
- Clean serial protocol between the detection script and the LED controller

## System Architecture

```
 ESP32-CAM  --(Wi-Fi / HTTP JPEG stream)-->  PC (YOLOv8 detection)
                                                    |
                                                    | (Serial / USB)
                                                    v
                                          ESP32 LED Controller
                                                    |
                                                    v
                                        Red / Yellow / Green LEDs
```

## Hardware Requirements

| Component                       | Notes                              |
|----------------------------------|-------------------------------------|
| ESP32-CAM module                 | AI-Thinker variant recommended      |
| USB-to-TTL (FTDI) programmer     | Needed to flash the ESP32-CAM       |
| ESP32 development board          | Drives the LED traffic light        |
| 3x LED modules (Red/Yellow/Green)| Or a pre-built traffic light rig    |
| Jumper wires                     | -                                    |
| 5V / 2A micro-USB power supply   | For the ESP32-CAM                   |
| Camera mount (optional)          | For a stable field of view          |

## Software Dependencies

- Arduino IDE with the ESP32 board package installed
- Python 3.8+
- Python packages: `opencv-python`, `ultralytics`, `requests`, `pyserial`, `numpy`

## Project Structure

```
Smart-Traffic-Light-Controller/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── esp32_cam/
│   └── esp32_cam.ino          # Firmware for the camera module
├── led_controller/
│   └── led_controller.ino     # Firmware for the LED traffic light
├── pc_detector/
│   └── traffic_controller.py  # YOLOv8 detection + decision logic
└── docs/
    └── demo_video_link.txt    # Link to a demo video
```

## Installation

### 1. Clone this repository

```bash
git clone https://github.com/kv-creates/Smart-Traffic-Light-Controller.git
cd Smart-Traffic-Light-Controller
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Flash the ESP32-CAM firmware

1. Open `esp32_cam/esp32_cam.ino` in the Arduino IDE.
2. Update the `ssid` and `password` constants with your Wi-Fi credentials.
3. Select board **AI Thinker ESP32-CAM** and the correct COM port.
4. Upload the sketch, then open the Serial Monitor at 115200 baud and note
   the IP address that is printed once the device connects to Wi-Fi.

### 4. Flash the LED controller firmware

1. Open `led_controller/led_controller.ino` in the Arduino IDE.
2. Connect the second ESP32 board (the one wired to the LEDs) to your PC.
3. Upload the sketch and leave the board connected over USB.

### 5. Configure and run the detection script

1. Open `pc_detector/traffic_controller.py`.
2. Set `ESP32_CAM_IP` to the IP address noted in step 3.
3. Uncomment the serial configuration lines and set `SERIAL_PORT` to match
   the LED controller's port (e.g. `COM3` on Windows, `/dev/ttyUSB0` on Linux/macOS).
4. Run the script:

   ```bash
   python pc_detector/traffic_controller.py
   ```

## How It Works

1. The ESP32-CAM continuously captures frames and serves the latest one as a
   JPEG image over HTTP.
2. The Python script polls that endpoint and runs YOLOv8 inference on each
   frame.
3. Detections belonging to vehicle classes (car, motorcycle, bus, truck) are
   counted.
4. If the count exceeds the configured threshold, the script sends the
   command `GREEN_LONG` to the LED controller over serial.
5. The LED controller extends the green phase (default 15 seconds), then
   transitions through yellow back to red.
6. If the threshold is not exceeded, the controller runs a standard fixed
   traffic light cycle instead.

## Configuration

| Setting                     | Location                                              | Default |
|------------------------------|--------------------------------------------------------|---------|
| Vehicle-count threshold      | `pc_detector/traffic_controller.py` (`VEHICLE_THRESHOLD`) | 50      |
| Green-light extension        | `led_controller/led_controller.ino` (`GREEN_EXTEND_MS`)   | 15000 ms |
| Detection polling interval   | `pc_detector/traffic_controller.py` (`POLL_INTERVAL`)     | 0.3 s   |

## Troubleshooting

- **ESP32-CAM won't stream** — double-check the Wi-Fi credentials and confirm
  the camera ribbon cable is fully seated.
- **No vehicles detected** — reposition the camera for a clearer view of the
  road, or lower the YOLO confidence threshold in the script.
- **Serial communication fails** — verify the COM port assigned to the LED
  controller and confirm the baud rate is set to 115200 on both ends.

## Future Improvements

- Add distance/perspective calibration to restrict counting to a defined
  road segment (e.g. 50–100 m from the camera).
- Run detection directly on the ESP32 using a TinyML model, removing the
  need for a PC.
- Build a web dashboard for remote monitoring and logging of traffic data.

## License

This project is released under the MIT License. See [LICENSE](LICENSE) for details.

## Author

Built by [kv-creates](https://github.com/kv-creates).
