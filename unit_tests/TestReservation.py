import unittest
import datetime
from classes.Reservation import Reservation

class TestReservation(unittest.TestCase):

    def setUp(self):
        # Fake database for testing
        self.res = Reservation()
        self.sample_start = datetime.datetime(2024, 1, 20, 9, 0)

        # Pretend the create function returns a reservation_id that we store
        self.reservation_id = self.res.create_reservation(
            office_hour_id=5,
            student_id=991991991,
            start_time=self.sample_start,
            status="reserved"
        )

    def test_create_reservation(self):
        # Should return an integer reservation ID
        self.assertIsInstance(self.reservation_id, int)

    def test_get_staff_id(self):
        staff_id = self.res.get_staff_id(self.reservation_id)
        self.assertEqual(staff_id, 5)  # office_hour_id = 5

    def test_get_officehour_id(self):
        office_hour = self.res.get_officehour_id(self.reservation_id)
        self.assertEqual(office_hour, 5)

    def test_get_status(self):
        status = self.res.get_status(self.reservation_id)
        self.assertEqual(status, "reserved")

    def test_cancel_reservation(self):
        result = self.res.cancel_reservation(self.reservation_id)
        self.assertTrue(result)

        # status should now be cancelled
        new_status = self.res.get_status(self.reservation_id)
        self.assertEqual(new_status, "cancelled")

if __name__ == "__main__":
    unittest.main()
