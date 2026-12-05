"""Read the VCNL4010, detect cabinet state and publish MQTT telemetry."""

import csv
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import adafruit_vcnl4010
import board
import paho.mqtt.client as mqtt

from detector import CabinetDetector

BROKER = "127.0.0.1"
PORT = 1883
TOPIC = "cabinet/01/status"
USERNAME = os.getenv("CABINET_MQTT_USERNAME", "cabinet_device")
PASSWORD = os.getenv("CABINET_MQTT_PASSWORD")
LOG_FILE = Path("logs/sensor_readings.csv")


def main():
    if not PASSWORD:
        raise RuntimeError(
            "Set CABINET_MQTT_PASSWORD in the local environment before starting."
        )

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    file_exists = LOG_FILE.exists() and LOG_FILE.stat().st_size > 0

    with LOG_FILE.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if not file_exists:
            writer.writerow(["timestamp", "sample", "proximity", "state"])
            csv_file.flush()

        i2c = board.I2C()
        sensor = adafruit_vcnl4010.VCNL4010(i2c)
        detector = CabinetDetector()
        sample_number = 0

        client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id="cabinet-device",
        )
        client.username_pw_set(USERNAME, PASSWORD)

        try:
            print("Connecting to MQTT broker...")
            client.connect(BROKER, PORT, keepalive=60)
            client.loop_start()
            print("Cabinet Watch publisher started")

            while True:
                proximity = sensor.proximity
                sample_number += 1
                previous_state = detector.state
                current_state = detector.update(proximity)
                timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

                payload = {
                    "state": current_state,
                    "proximity": proximity,
                    "sample": sample_number,
                    "timestamp": int(time.time()),
                }

                info = client.publish(TOPIC, json.dumps(payload), qos=1)
                info.wait_for_publish(timeout=5)

                writer.writerow([
                    timestamp,
                    sample_number,
                    proximity,
                    current_state,
                ])
                csv_file.flush()

                print(
                    f"Sample: {sample_number} | "
                    f"Proximity: {proximity} | State: {current_state}"
                )
                if current_state != previous_state:
                    print(f"STATE CHANGE: {previous_state} -> {current_state}")

                time.sleep(1)

        except KeyboardInterrupt:
            print("\nPublisher stopped.")
        finally:
            client.loop_stop()
            client.disconnect()
            i2c.deinit()


if __name__ == "__main__":
    main()
