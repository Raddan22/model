import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import bookings as booking_logic


class TestBookingStateMachine(unittest.TestCase):
    def test_allowed_transitions(self):
        self.assertEqual(booking_logic.next_state("Requested", "confirm"), "Confirmed")
        self.assertEqual(booking_logic.next_state("Requested", "cancel"), "Cancelled")
        self.assertEqual(booking_logic.next_state("Confirmed", "cancel"), "Cancelled")
        self.assertEqual(booking_logic.next_state("Confirmed", "complete"), "Completed")

    def test_rejected_combinations(self):
        states = ["Requested", "Confirmed", "Cancelled", "Completed"]
        events = ["confirm", "cancel", "complete"]
        allowed = set(booking_logic.TRANSITIONS.keys())

        for state in states:
            for event in events:
                if (state, event) not in allowed:
                    with self.assertRaises(booking_logic.NotAllowed, msg=f"{state} x {event}"):
                        booking_logic.next_state(state, event)


if __name__ == "__main__":
    unittest.main()
