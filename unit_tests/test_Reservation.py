
from django.test import TestCase
import datetime
from django.utils import timezone

from classes.Reservation import Reservation
from classes.User import User
from SchedulerApp.models import (
    OfficeHourModel,
    UserModel,
    UserRole,
    CourseModel,
    ReservationModel,
    ReservationStatus,
)

class TestReservation(TestCase):

    def setUp(self):
        self.res = Reservation()
        self.sample_start = timezone.make_aware(datetime.datetime(2024, 1, 20, 9, 0))


        # --- Create Users ---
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

        # CREATE OFFICE HOUR — NO course_id field
        self.office_hour = OfficeHourModel.objects.create(
            staff_id=self.ta,
            day_of_week="M",
            start_time=datetime.time(9, 0),
            end_time=datetime.time(10, 0),
            location="Test"
        )

        # link course → office hour through junction table
        from SchedulerApp.models import CourseOfficeHourAssignmentModel
        CourseOfficeHourAssignmentModel.objects.create(
            course=self.course,
            office_hour=self.office_hour
        )

        self.student = UserModel.objects.create(
            email="student@test.com",
            password="pass",
            first_name="Test",
            last_name="Student",
            role=UserRole.STUDENT
        )

        # Create a reservation
        self.reservation_id = self.res.create_reservation(
            office_hour_id=self.office_hour.office_hour_id,
            student_id=self.student.id,
            course_id=self.course.code,
            start_time=self.sample_start,
            status="reserved"
        )

    # Default Constructor
    def test_reservation_init_assigns_values(self):
        end_time = self.sample_start + datetime.timedelta(hours=1)

        reservation = Reservation(
            office_hour_id=self.office_hour.office_hour_id,
            student_id=self.student.id,
            course_id=self.course.code,
            start_time=self.sample_start,
            end_time=end_time,
            status="Reserved"
        )

        self.assertEqual(reservation.office_hour_id, self.office_hour.office_hour_id)
        self.assertEqual(reservation.student_id, self.student.id)
        self.assertEqual(reservation.course_id, self.course.code)
        self.assertEqual(reservation.start_time, self.sample_start)
        self.assertEqual(reservation.end_time, end_time)
        self.assertEqual(reservation.status, "Reserved")

    def test_reservation_init_defaults(self):
        reservation = Reservation()

        self.assertIsNone(reservation.office_hour_id)
        self.assertIsNone(reservation.student_id)
        self.assertIsNone(reservation.course_id)
        self.assertIsNone(reservation.start_time)
        self.assertIsNone(reservation.end_time)
        self.assertIsNone(reservation.status)

    def test_reservation_init_allows_invalid_types(self):
        reservation = Reservation(
            office_hour_id="not an int",
            student_id=[],
            course_id={},
            start_time="not datetime",
            end_time=123,
            status=999
        )

        self.assertEqual(reservation.office_hour_id, "not an int")
        self.assertEqual(reservation.student_id, [])
        self.assertEqual(reservation.course_id, {})
        self.assertEqual(reservation.start_time, "not datetime")
        self.assertEqual(reservation.end_time, 123)
        self.assertEqual(reservation.status, 999)

    # -----------------------------------------------------
    # BASIC CREATION TEST
    # -----------------------------------------------------
    def test_create_reservation_returns_integer(self):
        self.assertIsInstance(self.reservation_id, int)

    def test_reservation_saved_correctly(self):
        res = ReservationModel.objects.get(pk=self.reservation_id)

        self.assertEqual(res.office_hour.office_hour_id, self.office_hour.office_hour_id)
        self.assertEqual(res.student.id, self.student.id)
        self.assertEqual(res.start_time, self.sample_start)
        self.assertEqual(res.end_time.hour, self.sample_start.hour + 1)
        self.assertEqual(res.status, "Reserved")  # capitalized in model

        # datatype checks
        self.assertIsInstance(res.start_time, datetime.datetime)
        self.assertIsInstance(res.end_time, datetime.datetime)
        self.assertIsInstance(res.status, str)

    # -----------------------------------------------------
    # GETTERS
    # -----------------------------------------------------
    def test_get_staff_id(self):
        staff_id = self.res.get_staff_id(self.reservation_id)
        self.assertEqual(staff_id.id, self.office_hour.staff_id.id)

    def test_get_officehour_id(self):
        office_hour_id = self.res.get_officehour_id(self.reservation_id)
        self.assertEqual(office_hour_id, self.office_hour.office_hour_id)

    def test_get_status(self):
        status = self.res.get_status(self.reservation_id)
        self.assertEqual(status, "reserved")

    def test_get_start_datetime(self):
        dt = self.res.get_start_datetime(self.reservation_id)
        self.assertEqual(dt, self.sample_start)
        self.assertIsInstance(dt, datetime.datetime)

    def test_get_end_datetime(self):
        dt = self.res.get_end_datetime(self.reservation_id)
        self.assertEqual(dt.hour, self.sample_start.hour + 1)
        self.assertIsInstance(dt, datetime.datetime)

    # -----------------------------------------------------
    # CANCEL RESERVATION
    # -----------------------------------------------------
    def test_cancel_reservation(self):
        result = self.res.cancel_reservation(self.reservation_id)
        self.assertTrue(result)

        status = self.res.get_status(self.reservation_id)
        self.assertEqual(status, "canceled")

    def test_cancel_reservation_invalid_id(self):
        result = self.res.cancel_reservation(999)  # nonexistent
        self.assertFalse(result)

    # -----------------------------------------------------
    # EDGE CASES: INVALID INPUTS
    # -----------------------------------------------------
    def test_create_reservation_invalid_office_hour_id(self):
        with self.assertRaises(ValueError):
            self.res.create_reservation(
                office_hour_id=-10,
                student_id=self.student.id,
                course_id=self.course.code,
                start_time=self.sample_start
            )

    def test_create_reservation_invalid_student_id(self):
        with self.assertRaises(ValueError):
            self.res.create_reservation(
                office_hour_id=self.office_hour.office_hour_id,
                student_id="abc",      # WRONG TYPE
                course_id=self.course.code,
                start_time=self.sample_start
            )

    def test_create_reservation_invalid_datetime(self):
        with self.assertRaises(ValueError):
            self.res.create_reservation(
                office_hour_id=self.office_hour.office_hour_id,
                student_id=self.student.id,
                course_id=self.course.code,
                start_time="not datetime"
            )
