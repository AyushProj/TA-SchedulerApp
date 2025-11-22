import unittest
import datetime
import classes.Office_hours as Office_hours

class TestOffice_hours(unittest.TestCase):
    def setUp(self):
        self.oh = Office_hours()

        # Pretend propose() creates an office hour and returns its ID
        self.office_hour_id = self.oh.propose(
            staff_id=10,
            course_id=999,
            status="PENDING",
            day_of_week="Monday",
            start_time=datetime.time(9, 0),
            end_time=datetime.time(10, 0),
            location='E100'
        )

    def test_propose_returns_int(self):
        self.assertIsInstance(self.office_hour_id, int)


    def test_get_staff_id(self):
        value = self.oh.get_staff_id(self.office_hour_id)
        self.assertEqual(value, 10)

    def test_get_course_id(self):
        value = self.oh.get_course_id(self.office_hour_id)
        self.assertEqual(value, 999)

    def test_get_start_time(self):
        value = self.oh.get_start_time(self.office_hour_id)
        self.assertEqual(value, datetime.time(9, 0))

    def test_get_end_time(self):
        value = self.oh.get_end_time(self.office_hour_id)
        self.assertEqual(value, datetime.time(10, 0))

    def test_get_day_of_week(self):
        value = self.oh.get_day_of_week(self.office_hour_id)
        self.assertEqual(value, "Monday")

    def test_approve(self):
        result = self.oh.approve(self.office_hour_id)
        self.assertTrue(result)


    def test_deny(self):
        result = self.oh.deny(self.office_hour_id)
        self.assertTrue(result)


    def test_delete(self):
        result = self.oh.delete(self.office_hour_id)
        self.assertTrue(result)


        with self.assertRaises(KeyError):
            self.oh.get_staff_id(self.office_hour_id)


if __name__ == "__main__":
    unittest.main()