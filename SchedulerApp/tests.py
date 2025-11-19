import datetime
from turtledemo.sorting_animate import instructions1
from xmlrpc.client import DateTime

from django.test import TestCase

from classes import *
from classes import User
from classes.Instructor import Instructor
from classes.TA import TA


# Create your tests here.

class TaTestCase(TestCase):

    def setUp(self):
        self.TA = TA(
            email="",
            first_name="",
            last_name="",
        )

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

