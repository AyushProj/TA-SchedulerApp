from django.test import TestCase
from SchedulerApp.models import (
    UserModel, CourseModel, OfficeHourModel, ReservationModel,
    UserRole, ReservationStatus, CourseOfficeHourAssignmentModel,
    StudentEnrollmentModel
)
from django.utils import timezone
from datetime import timedelta, time


class StudentReservationAcceptanceTests(TestCase):
    """
    Acceptance tests for student reservation functionality.
    """

    def setUp(self):
        # Create student
        self.student = UserModel.objects.create(
            email="student@example.com",
            first_name="Student",
            last_name="User",
            role=UserRole.STUDENT,
            password="studentpass",
        )

        # Create instructor/staff
        self.instructor = UserModel.objects.create(
            email="professor@example.com",
            first_name="Professor",
            last_name="Smith",
            role=UserRole.INSTRUCTOR,
            password="instructorpass"
        )

        # Create course
        self.course = CourseModel.objects.create(
            code=101,
            name="Computer Science",
            section="001",
            instructorId=self.instructor.id,
        )

        # Enroll student in course
        StudentEnrollmentModel.objects.create(
            student=self.student,
            course=self.course
        )

        # Create office hour
        self.office_hour = OfficeHourModel.objects.create(
            staff_id=self.instructor,
            day_of_week="W",
            start_time=time(10, 0),
            end_time=time(12, 0),
            location="EMS 250",
            status="APPROVED"
        )

        # Link office hour to course
        CourseOfficeHourAssignmentModel.objects.create(
            course=self.course,
            office_hour=self.office_hour
        )

        # Set up session
        session = self.client.session
        session['user_id'] = self.student.id
        session['user_email'] = self.student.email
        session['user_role'] = self.student.role
        session.save()

        # Calculate next Wednesday
        today = timezone.localdate()
        days_until_wednesday = (2 - today.weekday()) % 7
        if days_until_wednesday == 0:
            days_until_wednesday = 7
        self.next_wednesday = today + timedelta(days=days_until_wednesday)
        self.week_start = self.next_wednesday - timedelta(days=self.next_wednesday.weekday())

    # ========== POSITIVE TESTS ==========

    def test_student_can_view_home_page(self):
        """Student can access their home page"""
        response = self.client.get("/student/")
        self.assertEqual(response.status_code, 200)

    def test_student_can_view_office_hours_grid(self):
        """Student can view office hours grid"""
        response = self.client.get("/student/office_hours/")
        self.assertEqual(response.status_code, 200)

    def test_student_can_view_reservation_confirmation_page(self):
        """Student can view reservation confirmation page"""
        url = f"/student/office_hours/reserve/{self.office_hour.office_hour_id}/"
        response = self.client.get(url, {
            "start": "10:00",
            "week_start": self.week_start.isoformat(),
            "day": "W"
        })
        self.assertEqual(response.status_code, 200)

    def test_student_can_create_reservation(self):
        """Student can create a valid reservation"""
        url = f"/student/office_hours/reserve/{self.office_hour.office_hour_id}/"
        response = self.client.post(url, {
            "start_time": "10:00",
            "course_id": self.course.code,
            "duration": "30",
            "week_start": self.week_start.isoformat(),
            "day": "W"
        })

        self.assertEqual(response.status_code, 302)
        self.assertIn("/student/office_hours/", response['Location'])

        # Verify created
        self.assertTrue(
            ReservationModel.objects.filter(
                student_id=self.student.id,
                office_hour=self.office_hour
            ).exists()
        )

    def test_student_can_view_upcoming_reservations(self):
        """Student can view their upcoming reservations"""
        future_start = timezone.now() + timedelta(days=7)
        ReservationModel.objects.create(
            student_id=self.student.id,
            office_hour=self.office_hour,
            course=self.course,
            start_time=future_start,
            end_time=future_start + timedelta(minutes=30),
            status=ReservationStatus.RESERVED
        )

        response = self.client.get("/student/reservations/")
        self.assertEqual(response.status_code, 200)

    def test_student_can_cancel_reservation_more_than_24_hours_before(self):
        """Student can cancel reservation >24 hours in advance"""
        future_start = timezone.now() + timedelta(hours=48)
        reservation = ReservationModel.objects.create(
            student_id=self.student.id,
            office_hour=self.office_hour,
            course=self.course,
            start_time=future_start,
            end_time=future_start + timedelta(minutes=30),
            status=ReservationStatus.RESERVED
        )

        response = self.client.post(f"/student/reservations/{reservation.id}/cancel/")

        self.assertEqual(response.status_code, 302)
        redirect_url = response['Location']
        self.assertTrue("success" in redirect_url.lower())

        reservation.refresh_from_db()
        self.assertEqual(reservation.status, ReservationStatus.CANCELED)

    # ========== NEGATIVE TESTS ==========

    def test_student_cannot_create_duplicate_reservation_for_same_course(self):
        """Student cannot have multiple reservations for same course"""
        future_start = timezone.now() + timedelta(days=7)
        ReservationModel.objects.create(
            student_id=self.student.id,
            office_hour=self.office_hour,
            course=self.course,
            start_time=future_start,
            end_time=future_start + timedelta(minutes=30),
            status=ReservationStatus.RESERVED
        )

        response = self.client.post(
            f"/student/office_hours/reserve/{self.office_hour.office_hour_id}/",
            {
                "start_time": "10:30",
                "course_id": self.course.code,
                "duration": "30",
                "week_start": self.week_start.isoformat(),
                "day": "W"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b"already" in response.content.lower() or
            b"upcoming reservation" in response.content.lower()
        )

    def test_student_cannot_cancel_reservation_within_24_hours(self):
        """Student cannot cancel reservation within 24 hours"""
        future_start = timezone.now() + timedelta(hours=12)
        reservation = ReservationModel.objects.create(
            student_id=self.student.id,
            office_hour=self.office_hour,
            course=self.course,
            start_time=future_start,
            end_time=future_start + timedelta(minutes=30),
            status=ReservationStatus.RESERVED
        )

        response = self.client.post(f"/student/reservations/{reservation.id}/cancel/")

        self.assertEqual(response.status_code, 302)
        redirect_url = response['Location']
        self.assertTrue("error" in redirect_url.lower())

        reservation.refresh_from_db()
        self.assertEqual(reservation.status, ReservationStatus.RESERVED)

    # ========== ACCESS CONTROL TESTS ==========

    def test_non_student_cannot_access_student_pages(self):
        """Non-students cannot access student pages"""
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session.save()

        response = self.client.get("/student/")
        self.assertEqual(response.status_code, 403)

    def test_student_cannot_cancel_other_student_reservation(self):
        """Student cannot cancel another student's reservation"""
        other_student = UserModel.objects.create(
            email="other@example.com",
            first_name="Other",
            last_name="Student",
            role=UserRole.STUDENT,
            password="pass"
        )

        future_start = timezone.now() + timedelta(days=7)
        other_reservation = ReservationModel.objects.create(
            student_id=other_student.id,
            office_hour=self.office_hour,
            course=self.course,
            start_time=future_start,
            end_time=future_start + timedelta(minutes=30),
            status=ReservationStatus.RESERVED
        )

        response = self.client.post(f"/student/reservations/{other_reservation.id}/cancel/")

        self.assertEqual(response.status_code, 404)

        other_reservation.refresh_from_db()
        self.assertEqual(other_reservation.status, ReservationStatus.RESERVED)

    def test_unauthenticated_user_redirected_to_login(self):
        """Unauthenticated users are redirected to login"""
        self.client.session.flush()

        response = self.client.get("/student/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response['Location'])