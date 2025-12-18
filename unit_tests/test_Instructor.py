from django.test import TestCase
from django.utils import timezone
import datetime

from classes.Instructor import Instructor
from SchedulerApp.models import (
    UserModel,
    UserRole,
    CourseModel,
    OfficeHourModel,
    ReservationModel,
    ReservationStatus,
    ReservationAttendanceStatus,
    StudentEnrollmentModel,
)


class TestInstructor(TestCase):

    def setUp(self):
        # Fix: define self.now so timedelta works
        self.now = timezone.now()

        # Create instructor record
        self.instructor_user = UserModel.objects.create(
            email="instructor@uwm.edu",
            first_name="Ben",
            last_name="Instructor",
            password="pass",
            role=UserRole.INSTRUCTOR
        )

        # Create TA
        self.ta = UserModel.objects.create(
            email="ta@uwm.edu",
            first_name="Bon",
            last_name="Jovi",
            password="pass",
            role=UserRole.TA
        )

        # Create student
        self.student = UserModel.objects.create(
            email="student@uwm.edu",
            first_name="Stu",
            last_name="Dent",
            password="pass",
            role=UserRole.STUDENT
        )

        # Instructor instance for calling class methods
        self.instructor = Instructor(
            email="instructor@uwm.edu",
            first_name="Ben",
            last_name="Instructor"
        )

        # Create course
        self.course = CourseModel.objects.create(
            code=10101,
            name="CS361",
            section="001",
            instructorId=self.instructor_user.id
        )

        # Enroll student
        StudentEnrollmentModel.objects.create(
            student=self.student,
            course=self.course
        )

        # Office hour
        self.office_hour = OfficeHourModel.objects.create(
            staff_id=self.instructor_user,
            day_of_week="M",
            start_time=datetime.time(9, 0),
            end_time=datetime.time(10, 0),
            location="EMS E250",
            status="APPROVED"
        )

        # Reservation — FIXED
        self.reservation = ReservationModel.objects.create(
            office_hour=self.office_hour,
            student=self.student,
            course=self.course,
            start_time=self.now + datetime.timedelta(hours=1),
            end_time=self.now + datetime.timedelta(hours=2),  # ✔ REQUIRED
            status=ReservationStatus.RESERVED,
        )

    #Constructor Tests
    def test_constructor_valid(self):
        instructor = Instructor(
            email="good@uwm.edu",
            first_name="Alice",
            last_name="Smith"
        )

        # No error
        self.assertIsNone(instructor.error)

        # Attributes correctly stored
        self.assertEqual(instructor.email, "good@uwm.edu")
        self.assertEqual(instructor.first_name, "Alice")
        self.assertEqual(instructor.last_name, "Smith")

        # Role is the correct enum
        self.assertEqual(instructor.role, UserRole.INSTRUCTOR)

    def test_constructor_invalid_email(self):
        instructor = Instructor(
            email="bademail",
            first_name="Alice",
            last_name="Smith"
        )
        self.assertIsNotNone(instructor.error)

    def test_constructor_empty_email(self):
        instructor = Instructor(
            email="",
            first_name="Alice",
            last_name="Smith"
        )
        self.assertIsNotNone(instructor.error)

    def test_constructor_empty_first_name(self):
        instructor = Instructor(
            email="inst@uwm.edu",
            first_name="",
            last_name="Smith"
        )
        self.assertIsNotNone(instructor.error)

    def test_constructor_empty_last_name(self):
        instructor = Instructor(
            email="inst@uwm.edu",
            first_name="Alice",
            last_name=""
        )
        self.assertIsNotNone(instructor.error)

    def test_constructor_first_name_too_long(self):
        long_name = "A" * 500
        instructor = Instructor(
            email="inst@uwm.edu",
            first_name=long_name,
            last_name="Smith"
        )
        self.assertIsNotNone(instructor.error)

    def test_constructor_last_name_too_long(self):
        long_name = "B" * 500
        instructor = Instructor(
            email="inst@uwm.edu",
            first_name="Alice",
            last_name=long_name
        )
        self.assertIsNotNone(instructor.error)




    # ------------------------------------------------------------
    # TEST: propose_office_hours()
    # ------------------------------------------------------------
    def test_propose_office_hours_success(self):
        start = datetime.time(10, 0)
        end = datetime.time(11, 0)

        msg = self.instructor.propose_office_hours(start, end, software="Zoom")
        self.assertEqual(msg, "Successfully proposed office hours")

        # Verify creation
        self.assertTrue(
            OfficeHourModel.objects.filter(start_time=start, end_time=end).exists()
        )

    def test_propose_office_hours_no_instructor(self):
        bad_inst = Instructor(email="missing@uwm.edu")
        msg = bad_inst.propose_office_hours(datetime.time(9, 0), datetime.time(10, 0), "Zoom")
        self.assertEqual(msg, "Error: Instructor not found")

    def test_propose_office_hours_no_course(self):
        CourseModel.objects.all().delete()
        msg = self.instructor.propose_office_hours(datetime.time(9, 0), datetime.time(10, 0), "Zoom")
        self.assertEqual(msg, "Error: No course available")

    # ------------------------------------------------------------
    # TEST: view_meeting_times()
    # ------------------------------------------------------------
    def test_view_meeting_times_returns_list(self):
        result = self.instructor.view_meeting_times(self.course.code)
        self.assertIsInstance(result, list)
        self.assertIn(self.office_hour, result)

    def test_view_meeting_times_invalid_course(self):
        result = self.instructor.view_meeting_times(99999)
        self.assertEqual(result, [])

    # ------------------------------------------------------------
    # TEST: view_upcoming_reservations()
    # ------------------------------------------------------------
    def test_view_upcoming_reservations(self):
        reservations = self.instructor.view_upcoming_reservations()
        self.assertEqual(len(reservations), 1)
        self.assertEqual(reservations[0].id, self.reservation.id)

    def test_view_upcoming_reservations_none(self):
        ReservationModel.objects.all().delete()
        reservations = self.instructor.view_upcoming_reservations()
        self.assertEqual(reservations, [])

    # ------------------------------------------------------------
    # TEST: record_attendance()
    # ------------------------------------------------------------
    def test_record_attendance_attended(self):
        msg = self.instructor.record_attendance(
            reservation_id=self.reservation.id,
            attendance="attended"
        )
        self.assertEqual(msg, "Successfully recorded attendance")
        self.reservation.refresh_from_db()

        self.assertEqual(self.reservation.attendance_status, ReservationAttendanceStatus.ATTENDED)

    def test_record_attendance_tardy_creates_report(self):
        msg = self.instructor.record_attendance(
            reservation_id=self.reservation.id,
            attendance="tardy"
        )
        self.reservation.refresh_from_db()
        self.assertEqual(self.reservation.attendance_status, ReservationAttendanceStatus.TARDY)


    def test_record_attendance_absent_creates_report(self):
        msg = self.instructor.record_attendance(
            reservation_id=self.reservation.id,
            attendance="absent"
        )

        self.reservation.refresh_from_db()
        self.assertEqual(self.reservation.attendance_status, ReservationAttendanceStatus.ABSENT)

    # ------------------------------------------------------------
    # TEST: approve_office_hours()
    # ------------------------------------------------------------
    def test_approve_office_hours_success(self):
        pending = OfficeHourModel.objects.create(
            staff_id=self.ta,
            day_of_week="T",
            start_time=datetime.time(12, 0),
            end_time=datetime.time(13, 0),
            location="EMS 300",
            status="PENDING"
        )

        msg = self.instructor.approve_office_hours(self.ta.id, pending.office_hour_id)
        self.assertEqual(msg, "Successfully approved office hours")

        pending.refresh_from_db()
        self.assertEqual(pending.status, "APPROVED")

    def test_approve_office_hours_not_found(self):
        msg = self.instructor.approve_office_hours(self.ta.id, 99999)
        self.assertEqual(msg, "Error: Office hour not found")

    def test_approve_office_hours_not_pending(self):
        msg = self.instructor.approve_office_hours(
            self.ta.id,
            self.office_hour.office_hour_id  # already APPROVED
        )
        self.assertEqual(msg, "Error: Can only approve pending office hours")

    # ------------------------------------------------------------
    # TEST: view_tardy_report()
    # ------------------------------------------------------------
    def test_view_tardy_report(self):
        # Create tardy report
        self.reservation = ReservationModel.objects.create(
            office_hour=self.office_hour,
            student=self.student,
            course=self.course,
            start_time=self.now + datetime.timedelta(hours=2),
            end_time=self.now + datetime.timedelta(hours=3),  # ✔ REQUIRED
            status=ReservationStatus.RESERVED,
            attendance_status=ReservationAttendanceStatus.TARDY,
        )

        result = self.instructor.view_tardy_report(self.course.code)
        self.assertEqual(len(result), 1)

    def test_view_tardy_report_invalid_course(self):
        result = self.instructor.view_tardy_report(99999)
        self.assertEqual(result, [])

    # ------------------------------------------------------------
    # TEST: upload_student_data()
    # ------------------------------------------------------------
    def test_upload_student_data_success(self):
        # Create the course object with matching course code
        course = CourseModel.objects.create(
            code=53212,
            name="Test Course",
            section="401",
            instructorId=1
        )

        instructor = Instructor(email="instructor@uwm.edu")

        result = instructor.upload_student_data(
            ["newstudent@uwm.edu"],
            course.code
        )

        self.assertEqual(result["created"], 1)
        self.assertEqual(result["linked"], 1)
        self.assertEqual(result["errors"], [])

    def test_upload_student_data_invalid_email(self):
        instructor = Instructor(email="instructor@uwm.edu")
        result = instructor.upload_student_data(["bademail"], 54321)

        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("Invalid email", result["errors"][0])

    # ------------------------------------------------------------
    # TEST: edit_student_data()
    # ------------------------------------------------------------
    def test_edit_student_data_success(self):
        msg = self.instructor.edit_student_data(
            self.student.id,
            {"email": "new@uwm.edu", "first_name": "New", "last_name": "Name"}
        )
        self.assertEqual(msg, "Successfully updated student data")

        updated = UserModel.objects.get(id=self.student.id)
        self.assertEqual(updated.email, "new@uwm.edu")

    def test_edit_student_data_invalid_email(self):
        msg = self.instructor.edit_student_data(
            self.student.id,
            {"email": "bad", "first_name": "A", "last_name": "B"}
        )
        self.assertEqual(msg, "Error: Invalid email format")

    def test_edit_student_data_missing_fields(self):
        msg = self.instructor.edit_student_data(
            self.student.id,
            {"email": "", "first_name": "A", "last_name": ""}
        )
        self.assertEqual(msg, "Error: This field is required")

    def test_edit_student_data_duplicate_email(self):
        # Create another student with the conflicting email
        UserModel.objects.create(
            email="conflict@uwm.edu",
            first_name="X",
            last_name="Y",
            password="pass",
            role=UserRole.STUDENT
        )

        msg = self.instructor.edit_student_data(
            self.student.id,
            {"email": "conflict@uwm.edu", "first_name": "New", "last_name": "Name"}
        )
        self.assertEqual(msg, "Error: Email already in use")

    def test_edit_student_data_not_found(self):
        msg = self.instructor.edit_student_data(99999, {})
        self.assertEqual(msg, "Error: Student not found")
