# Cabinet Watch: IoT Cabinet Access Monitoring

Cabinet Watch is a small IoT prototype that detects whether a physical cabinet is open or closed. A Raspberry Pi 5 reads a VCNL4010 proximity sensor, classifies the cabinet state, and publishes telemetry to a local MQTT broker. A separate monitor subscribes to the MQTT topic from a laptop through an SSH tunnel.

**Project status:** Working prototype; evaluation is in progress. The normal-lighting samples currently documented here are preliminary and are not the complete evaluation.

## Architecture

```text
Shoebox cabinet + lid
        |
   VCNL4010 sensor
        | I2C
 Raspberry Pi 5
  - sensor reader
  - state detector
  - MQTT publisher (cabinet_device)
        |
   Mosquitto broker
   127.0.0.1:1883
        |
   SSH local port forward
        |
 Laptop monitor (cabinet_viewer)
```

The broker listens on loopback on the Raspberry Pi. Remote access is intended to pass through SSH port forwarding rather than exposing MQTT directly to the network.

## Hardware

- Raspberry Pi 5
- VCNL4010 proximity sensor breakout
- Breadboard and jumper wires
- microSD card and Raspberry Pi power supply
- Cardboard shoebox/lid used as a cabinet model
- Laptop used for remote monitoring

### Sensor wiring (Pi physical header)

| VCNL4010 | Raspberry Pi 5 |
|---|---|
| VIN | Pin 1 (3.3 V) |
| SDA | Pin 3 (GPIO2 / SDA) |
| SCL | Pin 5 (GPIO3 / SCL) |
| GND | Pin 6 (GND) |

The sensor was detected on I2C bus 1 at address `0x13` in the current setup.

## Software

- Raspberry Pi OS Lite (64-bit)
- Python 3 and a virtual environment
- Adafruit Blinka
- Adafruit CircuitPython VCNL4010 driver
- Eclipse Mosquitto and Mosquitto clients
- Paho MQTT Python client
- SSH

## Detection logic

The current preliminary thresholds are:

- OPEN when proximity is at or below 2200
- CLOSED when proximity is at or above 2230
- Between 2200 and 2230, retain the last confirmed state
- Require two consecutive samples in a candidate range before confirming a state
- Begin in UNKNOWN until a state is confirmed

The sensor is sampled approximately once per second. These thresholds were chosen from initial measurements in this physical setup. They must be re-evaluated under additional lighting, positioning and environmental conditions before claiming robust performance.

## MQTT design

Topic: `cabinet/01/status`

The publisher sends JSON messages containing:

- `state`
- `proximity`
- `sample`
- `timestamp`

Two broker users are configured:

- `cabinet_device`: write access to `cabinet/01/status`
- `cabinet_viewer`: read access to `cabinet/01/status`

Anonymous access is disabled. The MQTT listener is bound to `127.0.0.1:1883` on the Pi. The monitor connects to the laptop's local forwarded port.

## Repository layout

```text
cabinet-watch-iot-security/
├── README.md
├── .gitignore
├── requirements-pi.txt
├── requirements-monitor.txt
├── src/
│   ├── detector.py
│   ├── publisher.py
│   └── monitor.py
├── config/
│   ├── mosquitto-cabinet-watch.conf.example
│   └── mosquitto-acl.example
├── docs/
│   ├── architecture.md
│   ├── security.md
│   └── evaluation-plan.md
└── tests/
    └── test_detector.py
```

CSV measurement logs and real credentials are intentionally not included. Keep local logs in `logs/`, and never commit passwords, private keys, Wi-Fi credentials, or the Mosquitto password database.

## Setup

### 1. Raspberry Pi

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/Emad-Etemad/cabinet-watch-iot-security.git
cd cabinet-watch-iot-security
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-pi.txt
```

Enable I2C with `sudo raspi-config` → Interface Options → I2C, reboot, then verify the sensor:

```bash
sudo i2cdetect -y 1
```

The current hardware setup reported the sensor at `0x13`.

Install and configure Mosquitto using the example configuration files in `config/`. The examples are templates; adapt them to your host and use your own strong passwords. Do not copy passwords into this repository.

### 2. Configure credentials locally

The scripts read the MQTT password from the `CABINET_MQTT_PASSWORD` environment variable. The username defaults to `cabinet_device` in the publisher and `cabinet_viewer` in the monitor.

On the Raspberry Pi (Bash), set the device credentials without putting the password directly in shell history:

```bash
export CABINET_MQTT_USERNAME=cabinet_device
read -s -p "Device MQTT password: " CABINET_MQTT_PASSWORD; echo
export CABINET_MQTT_PASSWORD
```

On macOS using the default Zsh shell, set the viewer credentials in the monitor terminal:

```bash
export CABINET_MQTT_USERNAME=cabinet_viewer
read -s "CABINET_MQTT_PASSWORD?Viewer MQTT password: "
export CABINET_MQTT_PASSWORD
```

These variables apply only to the terminal session in which they are set. Never commit real passwords or credential files.

### 3. Start the publisher on the Pi

```bash
source .venv/bin/activate
python src/publisher.py
```

### 4. Start an SSH tunnel from the laptop

```bash
ssh -L 1883:127.0.0.1:1883 <pi-user>@<pi-address>
```

Keep this SSH session open.

### 5. Start the monitor on the laptop

In a separate laptop terminal, set the viewer credentials as shown above, then run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-monitor.txt
python src/monitor.py
```

The monitor subscribes to `cabinet/01/status` via the local forwarded port.

## Evaluation

See [docs/evaluation-plan.md](docs/evaluation-plan.md). The planned evaluation includes repeated open/close transitions under normal and dimmer lighting, false-positive observations during closed-box periods, publisher outage detection/recovery, and MQTT authorization tests.

Initial normal-lighting samples have shown a separation between the observed OPEN and CLOSED readings in the current setup. This is preliminary evidence only; it is not a substitute for the complete planned test set.

## Limitations

- Proximity readings can be affected by sensor alignment, lid geometry, ambient conditions and mounting stability.
- Thresholds are specific to the current prototype and require further validation.
- An outage means the monitor has no recent valid sensor message; it does not prove why the device stopped reporting.
- Open/close events that happen entirely during an outage cannot be reconstructed from the received telemetry.
- MQTT currently uses local broker access through SSH forwarding; transport and broker deployment should be reviewed before production use.

## Contributors

- Emad Etemad
- Nikoo Veisi

## License

No license has been selected yet. Add a license before inviting reuse or contributions.
