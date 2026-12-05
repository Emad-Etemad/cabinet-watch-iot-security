# Evaluation plan and current evidence

## Objectives

Evaluate:
1. State-transition detection under normal lighting.
2. State-transition detection under dimmer lighting without threshold retuning.
3. False OPEN classifications while the box remains closed.
4. Detection of publisher outages and recovery.
5. MQTT authentication and least-privilege topic authorization.

## Planned test cases

### A. Calibration

Collect repeated readings with the lid fully closed and fully open. Record sample count, minimum, maximum, mean and spread. Confirm that thresholds are separated by a margin appropriate to the observed readings.

Current preliminary thresholds:
- OPEN: proximity <= 2200
- CLOSED: proximity >= 2230
- Intermediate: retain last confirmed state

### B. Normal-lighting transitions

Perform 10 open/close cycles under ordinary lighting. Record whether each opening is detected within three seconds and whether any false OPEN state occurs.

Target from the project plan: at least 18 of 20 openings detected within three seconds.

### C. Dimmer-lighting transitions

Repeat 10 cycles under dimmer lighting without changing thresholds. Record failures and any need for recalibration.

### D. Closed-box false positives

Run two additional five-minute closed-box trials. Count any false OPEN classifications.

Target from the project plan: no more than one false OPEN across these trials.

### E. Availability

Stop the publisher three times for 15 seconds. Verify the monitor warns within six seconds. Restart the publisher and verify fresh data is received.

### F. MQTT authorization

Verify:
- Anonymous client is rejected.
- Device client can publish to the status topic.
- Viewer client can subscribe/read from the status topic.
- Viewer client cannot publish to the status topic.

## Preliminary measurements already observed

The following readings were pasted from early normal-lighting tests during development. They are preliminary prototype observations, not the complete formal evaluation.

### Dataset 1: initial closed-to-open run

- 62 samples.
- Initial readings classified CLOSED after startup confirmation.
- CLOSED readings were approximately 2235–2261 in the recorded run.
- A reading of 2180 at sample 32 remained CLOSED because it was only the first OPEN-range candidate.
- OPEN was confirmed at sample 33 after the next qualifying reading (2172).

### Dataset 2: open-to-closed run

- 70 samples.
- OPEN was confirmed at sample 2 after startup.
- A reading of 2216 at sample 33 fell in the intermediate band; state remained OPEN.
- A reading of 2250 at sample 34 was the first CLOSED-range candidate.
- CLOSED was confirmed at sample 35 (2255).
- Subsequent CLOSED readings in this run were approximately 2250–2263.

These two datasets demonstrate both state transitions in the tested setup. They do not establish the full 10-cycle, dim-light, false-positive or formal availability targets.

## Results table to complete

| Test | Planned trials | Recorded result | Status |
|---|---:|---|---|
| Normal lighting | 10 open/close cycles | Not yet consolidated | In progress |
| Dimmer lighting | 10 open/close cycles | Not yet recorded | Pending |
| Closed-box false positives | 2 x 5 minutes | Not yet recorded | Pending |
| Publisher outage | 3 x 15 seconds | Initial functional test observed; formal trials pending | In progress |
| MQTT ACL | Anonymous/device/viewer checks | Initial authorization checks passed | Initial test passed |

## Data integrity

Save each test run as a separate CSV file. Keep raw readings unchanged and document lighting, box position, sensor mounting, test time and any deviations. Do not fabricate missing measurements or report planned tests as completed.
