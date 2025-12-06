from django.test import TestCase
import datetime

from SchedulerApp.models import UserModel, CourseModel
from classes.Office_hours import Office_hours
from classes.User import User

class TestOffice_hours(TestCase):

    def setUp(self):
        self.oh = Office_hours()
        self.ta = UserModel.objects.create(
            email="ta@uwm.edu",
            first_name="Bon",
            last_name="Jovic",
            password="password",
            role="ta"
        )
        self.instructor = UserModel.objects.create(
            email="instructor@uwm.edu",
            first_name="Ben",
            last_name="Instructor",
            password="password",
            role="Instructor"
        )
        self.course = CourseModel.objects.create(
            code=10101,
            name="CS361",
            section="001",
            instructorId=User.get_id_by_email(self.instructor.email),
        )

        # FIX: pass course_ids list, not course_id
        self.office_hour_id = self.oh.propose(
            staff_id=User.get_id_by_email(self.ta.email),
            day_of_week="Monday",
            course_ids=[10101],
            start_time=datetime.time(9, 0),
            end_time=datetime.time(10, 0),
            location='E100',
            status="PENDING"
        )

    def test_propose_returns_int(self):
        self.assertIsInstance(self.office_hour_id, int)


    def test_get_staff_id(self):
        value = self.oh.get_staff_id(self.office_hour_id)
        self.assertEqual(value, self.ta.id)

    def test_get_courses(self):
        courses = self.oh.get_courses(self.office_hour_id)
        self.assertEqual(courses.count(), 1)
        self.assertEqual(courses.first().code, 10101)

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