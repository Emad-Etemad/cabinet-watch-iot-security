# Security design

## Implemented controls

- Anonymous MQTT connections are disabled.
- MQTT username/password authentication is enabled.
- The broker uses topic-level ACLs.
- `cabinet_device` is permitted to write only to `cabinet/01/status`.
- `cabinet_viewer` is permitted to read only from `cabinet/01/status`.
- The MQTT listener is bound to `127.0.0.1` on the Raspberry Pi.
- Remote monitoring uses SSH local port forwarding.
- The actual password database and credentials are excluded from this repository.

## Verification performed so far

The prototype was tested for:
- Anonymous subscription rejected as unauthorized.
- Viewer subscription to the status topic accepted.
- Viewer publication rejected as unauthorized.
- Device publication accepted and received by the viewer.

These are results reported from the development setup; rerun the tests after changing broker configuration or credentials.

## Credential handling

Create the Mosquitto password database locally with `mosquitto_passwd`. Do not commit the password database, raw passwords, SSH private keys, or Wi-Fi credentials.

The Python programs read the MQTT password from the `CABINET_MQTT_PASSWORD` environment variable. Set it in the local terminal session before running the relevant program.

## Limitations and future improvements

- Username/password authentication is not equivalent to mutual TLS.
- This prototype assumes the SSH host is trusted and its host key is verified.
- Credentials supplied via environment variables may be visible to privileged local processes; use a dedicated secret-management approach for a deployed system.
- Consider TLS and certificate-based client authentication if the broker is ever exposed beyond loopback/SSH forwarding.
- Add structured logging, broker connection retry/backoff, and explicit handling for sensor and publish failures before treating this as a robust unattended system.
