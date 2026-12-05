import unittest

from src.detector import CabinetDetector


class CabinetDetectorTests(unittest.TestCase):
    def test_initial_state_is_unknown(self):
        detector = CabinetDetector()
        self.assertEqual(detector.state, "UNKNOWN")

    def test_open_requires_two_consecutive_samples(self):
        detector = CabinetDetector()
        self.assertEqual(detector.update(2100), "UNKNOWN")
        self.assertEqual(detector.update(2100), "OPEN")

    def test_closed_requires_two_consecutive_samples(self):
        detector = CabinetDetector()
        detector.update(2100)
        detector.update(2100)
        self.assertEqual(detector.update(2300), "OPEN")
        self.assertEqual(detector.update(2300), "CLOSED")

    def test_intermediate_reading_retains_state_and_resets_candidate(self):
        detector = CabinetDetector()
        detector.update(2100)
        detector.update(2100)
        self.assertEqual(detector.update(2250), "OPEN")
        self.assertEqual(detector.update(2300), "OPEN")
        self.assertEqual(detector.update(2300), "CLOSED")

    def test_single_candidate_does_not_change_state(self):
        detector = CabinetDetector()
        self.assertEqual(detector.update(2300), "UNKNOWN")
        self.assertEqual(detector.update(2100), "UNKNOWN")
        self.assertEqual(detector.update(2100), "OPEN")

    def test_non_numeric_reading_raises(self):
        detector = CabinetDetector()
        with self.assertRaises(TypeError):
            detector.update("not-a-number")


if __name__ == "__main__":
    unittest.main()
