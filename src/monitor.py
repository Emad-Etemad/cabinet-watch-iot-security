"""Subscribe to cabinet state telemetry and report stale/offline publisher."""

import json
import os
import time

import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT = 1883
TOPIC = "cabinet/01/status"
USERNAME = os.getenv("CABINET_MQTT_USERNAME", "cabinet_viewer")
PASSWORD = os.getenv("CABINET_MQTT_PASSWORD")
TIMEOUT = 5

last_message_time = None
offline_reported = False


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to Cabinet Watch MQTT broker")
        client.subscribe(TOPIC, qos=0)
    else:
        print(f"Connection failed: {reason_code}")


def on_message(client, userdata, message):
    global last_message_time, offline_reported

    try:
        data = json.loads(message.payload.decode("utf-8"))
        required = {"state", "proximity", "sample"}
        if not required.issubset(data):
            raise ValueError("message is missing required fields")

        last_message_time = time.monotonic()
        if offline_reported:
            print("CONNECTION RESTORED: Receiving fresh sensor data")
            offline_reported = False

        print(
            f"Cabinet: {data['state']} | "
            f"Proximity: {data['proximity']} | "
            f"Sample: {data['sample']}"
        )
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as error:
        print(f"Invalid MQTT message: {error}")


def main():
    global offline_reported

    if not PASSWORD:
        raise RuntimeError(
            "Set CABINET_MQTT_PASSWORD in the local environment before starting."
        )

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="cabinet-monitor",
    )
    client.username_pw_set(USERNAME, PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message

    print("Starting Cabinet Watch monitor...")
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()

    try:
        while True:
            if last_message_time is not None:
                elapsed = time.monotonic() - last_message_time
                if elapsed > TIMEOUT and not offline_reported:
                    print("WARNING: CABINET DEVICE OFFLINE")
                    offline_reported = True
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nMonitor stopped.")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
