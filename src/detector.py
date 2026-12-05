"""Threshold-based cabinet state detector with two-sample confirmation."""

OPEN_THRESHOLD = 2200
CLOSED_THRESHOLD = 2230
CONFIRMATION_SAMPLES = 2


class CabinetDetector:
    """Classify proximity readings as OPEN or CLOSED.

    Readings between thresholds retain the last confirmed state.
    The initial state remains UNKNOWN until a candidate is confirmed.
    """

    def __init__(self):
        self.state = "UNKNOWN"
        self.candidate_state = None
        self.consecutive_samples = 0

    def update(self, proximity):
        if not isinstance(proximity, (int, float)):
            raise TypeError("proximity must be numeric")

        if proximity <= OPEN_THRESHOLD:
            candidate = "OPEN"
        elif proximity >= CLOSED_THRESHOLD:
            candidate = "CLOSED"
        else:
            self.candidate_state = None
            self.consecutive_samples = 0
            return self.state

        if candidate == self.state:
            self.candidate_state = None
            self.consecutive_samples = 0
            return self.state

        if candidate == self.candidate_state:
            self.consecutive_samples += 1
        else:
            self.candidate_state = candidate
            self.consecutive_samples = 1

        if self.consecutive_samples >= CONFIRMATION_SAMPLES:
            self.state = candidate
            self.candidate_state = None
            self.consecutive_samples = 0

        return self.state
