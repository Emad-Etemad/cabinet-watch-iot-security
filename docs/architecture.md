# Architecture

## Components

1. **Physical model:** cardboard shoebox and lid represent a cabinet.
2. **Sensor:** VCNL4010 proximity sensor mounted facing the lid.
3. **Edge device:** Raspberry Pi 5 reads sensor values over I2C and executes the state detector.
4. **MQTT publisher:** sends JSON telemetry to `cabinet/01/status`.
5. **Broker:** Mosquitto listens on `127.0.0.1:1883` on the Pi and enforces authentication and topic ACLs.
6. **Remote monitor:** laptop subscribes through an SSH local port forward and reports stale data.

## Message format

Example payload (illustrative values):

```json
{
  "state": "CLOSED",
  "proximity": 2256,
  "sample": 12,
  "timestamp": 1796515200
}
```

The timestamp field is Unix time in seconds. CSV logs use an ISO-8601 UTC timestamp.

## Data flow

The publisher samples at approximately one-second intervals. The detector requires two consecutive readings in the OPEN or CLOSED region before changing the confirmed state. Intermediate readings do not change the confirmed state.

The publisher sends the current state and raw reading to the broker. The laptop monitor subscribes to the topic over an SSH tunnel. If no valid message arrives for more than five seconds after at least one message has been received, the monitor prints an offline warning. On the next valid message it reports that data has resumed.

## Network boundary

The MQTT broker is configured to bind to loopback on the Pi. The laptop uses SSH local forwarding:

```bash
ssh -L 1883:127.0.0.1:1883 <pi-user>@<pi-address>
```

This design avoids exposing the MQTT listener directly to the local Wi-Fi network.
