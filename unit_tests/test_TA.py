import datetime
from django.test import TestCase

from SchedulerApp.models import UserRole
from classes.TA import TA


# Create your tests here.

class TaTestCase(TestCase):

    def setUp(self):
        self.TA = TA(
            email="",
            first_name="",
            last_name="",
        )

    #constructor test case
    def test_constructor_valid(self):
        ta = TA(
            email="ta@uwm.edu",
            first_name="Jane",
            last_name="Doe",
        )

        # Constructor should succeed
        self.assertIsNone(ta.error)

        # Attributes stored correctly
        self.assertEqual(ta.email, "ta@uwm.edu")
        self.assertEqual(ta.first_name, "Jane")
        self.assertEqual(ta.last_name, "Doe")

        # Role must be ENUM, not string "ta"
        self.assertEqual(ta.role, UserRole.TA)


    def test_constructor_invalid_email(self):
        ta = TA(
            email="invalidemail",
            first_name="Jane",
            last_name="Doe",
        )
        self.assertIsNotNone(ta.error)


    def test_constructor_empty_email(self):
        ta = TA(
            email="",
            first_name="Jane",
            last_name="Doe",
        )
        self.assertIsNotNone(ta.error)


    def test_constructor_empty_first_name(self):
        ta = TA(
            email="ta@uwm.edu",
            first_name="",
            last_name="Doe",
        )
        self.assertIsNotNone(ta.error)


    def test_constructor_empty_last_name(self):
        ta = TA(
            email="ta@uwm.edu",
            first_name="Jane",
            last_name="",
        )
        self.assertIsNotNone(ta.error)


    def test_constructor_first_name_too_long(self):
        long_name = "A" * 500
        ta = TA(
            email="ta@uwm.edu",
            first_name=long_name,
            last_name="Doe",
        )
        self.assertIsNotNone(ta.error)


    def test_constructor_last_name_too_long(self):
        long_name = "B" * 500
        ta = TA(
            email="ta@uwm.edu",
            first_name="Jane",
            last_name=long_name,
        )
        self.assertIsNotNone(ta.error)



    def test_propose_office_hours(self):
        start = datetime.time(hour=12)
        end = datetime.time(hour=13)
        response = self.TA.propose_office_hours(start, end, "MSTeams")
        self.assertEqual(response, "Successfully proposed office hours")


    def test_view_meeting_times(self):
        response = self.TA.view_meeting_times(1000)
        self.assertEqual(response, "List of meeting times")

    def test_view_upcoming_reservations(self):
        response = self.TA.view_upcoming_reservations()
        self.assertEqual(response, "List of upcoming reservations")

    def test_record_attendance(self):
        response = self.TA.record_attendance(
            991000001,
            1113,
            "Attended")

        self.assertEqual(response, "Successfully recorded attendance")

