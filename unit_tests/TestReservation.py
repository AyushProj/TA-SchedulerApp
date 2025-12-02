from django.test import TestCase
import datetime

from classes.Course import Course
from classes.Reservation import Reservation
from classes.User import User
from SchedulerApp.models import OfficeHourModel, UserModel, UserRole, CourseModel


class TestReservation(TestCase):

    def setUp(self):
        self.res = Reservation()
        self.sample_start = datetime.datetime(2024, 1, 20, 9, 0)

        self.ta = UserModel.objects.create(
            email="ta@uwm.edu",
            first_name="Bon",
            last_name="Jovi",
            password="password",
            role="TA"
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

        # Create required DB rows
        self.office_hour = OfficeHourModel.objects.create(
            staff_id_id=User.get_id_by_email(self.ta.email),
            course_id_id=10101,
            day_of_week='M',
            start_time=datetime.time(9, 0),
            end_time=datetime.time(10, 0),
            location="Test"
        )

        self.student = UserModel.objects.create(
            email="student@test.com",
            password="pass",
            first_name="Test",
            last_name="Student",
            role=UserRole.STUDENT
        )

        self.reservation_id = self.res.create_reservation(
            office_hour_id=self.office_hour.office_hour_id,
            student_id=self.student.id,
            start_time=self.sample_start,
            status="reserved"
        )

    def test_create_reservation(self):
        # Should return an integer reservation ID
        self.assertIsInstance(self.reservation_id, int)

    def test_get_staff_id(self):
        staff_id = self.res.get_staff_id(self.reservation_id)
        self.assertEqual(staff_id, self.office_hour.staff_id)

    def test_get_officehour_id(self):
        office_hour = self.res.get_officehour_id(self.reservation_id)
        self.assertEqual(office_hour, self.office_hour.office_hour_id)

    def test_get_status(self):
        status = self.res.get_status(self.reservation_id)
        self.assertEqual(status, "reserved")

    def test_cancel_reservation(self):
        result = self.res.cancel_reservation(self.reservation_id)
        self.assertTrue(result)

        # status should now be cancelled
        new_status = self.res.get_status(self.reservation_id)
        self.assertEqual(new_status, "canceled")
