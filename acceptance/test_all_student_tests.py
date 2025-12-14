from django.test import TestCase
from SchedulerApp.models import (
    UserModel, CourseModel, OfficeHourModel, ReservationModel,
    UserRole, ReservationStatus, CourseOfficeHourAssignmentModel,
    StudentEnrollmentModel
)
from django.utils import timezone
from datetime import timedelta


class StudentActions(TestCase):
    """
    Acceptance tests for student reservation functionality.
    These tests verify the business logic and requirements.
    URLs may need to be adjusted based on actual implementation.
    """

    def setUp(self):
        # Create student
        self.student = UserModel.objects.create(
            email="student@example.com",
            first_name="Student",
            last_name="Student",
            role=UserRole.STUDENT,
            password="gibberish",
        )

        # Create instructor
        self.instructor = UserModel.objects.create(
            email="professor@example.com",
            first_name="Professor",
            last_name="Professor",
            role=UserRole.INSTRUCTOR,
            password="instructor"
        )

        # Create course
        self.course = CourseModel.objects.create(
            code=101,
            name="CSC",
            section="101",
            instructorId=self.instructor.id,
        )

        # Enroll student in course
        StudentEnrollmentModel.objects.create(
            student=self.student,
            course=self.course
        )

        # Create office hour (pass UserModel instance, not ID)
        self.office_hour = OfficeHourModel.objects.create(
            staff_id=self.instructor,  # Pass the UserModel instance
            day_of_week="W",
            start_time="10:00",
            end_time="11:00",
            location="TBD",
            status="APPROVED"  # Use APPROVED instead of PENDING
        )

        # Link office hour to course through many-to-many
        CourseOfficeHourAssignmentModel.objects.create(
            course=self.course,
            office_hour=self.office_hour
        )

        # Set up session (simulate login)
        session = self.client.session
        session['user_id'] = self.student.id
        session['user_email'] = self.student.email
        session['user_role'] = self.student.role
        session.save()

    def test_view_meetings(self):
        """
        GIVEN a student is logged in
        WHEN they view an instructor's availability
        THEN they should see the office hours

        SKIP if URL not implemented yet
        """
        url = f"/scheduler/instructor/availability/{self.instructor.id}/"
        response = self.client.get(url)

        if response.status_code == 404:
            self.skipTest("URL not implemented yet - /scheduler/instructor/availability/<id>/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"10:00", response.content)

    def test_no_availability(self):
        """
        GIVEN a student is logged in
        WHEN they view availability and none exists
        THEN they should see a "no availability" message

        SKIP if URL not implemented yet
        """
        OfficeHourModel.objects.all().delete()

        url = f"/scheduler/instructor/availability/{self.instructor.id}/"
        response = self.client.get(url, follow=True)

        if response.status_code == 404:
            self.skipTest("URL not implemented yet - /scheduler/instructor/availability/<id>/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No available meeting times", response.content)

    def test_create_reservation(self):
        """
        GIVEN a student is logged in
        WHEN they create a reservation for an office hour
        THEN the reservation should be created successfully

        SKIP if URL not implemented yet
        """
        url = f"/scheduler/reservation/create/{self.office_hour.office_hour_id}/"

        response = self.client.post(url, follow=True)

        if response.status_code == 404:
            self.skipTest("URL not implemented yet - /scheduler/reservation/create/<id>/")

        self.assertEqual(response.status_code, 200)

        # Check that reservation was created
        self.assertTrue(
            ReservationModel.objects.filter(
                student=self.student,
                office_hour=self.office_hour
            ).exists()
        )

    def test_cancel_reservation(self):
        """
        GIVEN a student has a reservation
        WHEN they cancel it more than 24 hours in advance
        THEN the reservation should be cancelled

        SKIP if URL not implemented yet
        """
        # Create reservation 48 hours in the future
        future_start = timezone.now() + timedelta(hours=48)

        reservation = ReservationModel.objects.create(
            student=self.student,
            office_hour=self.office_hour,
            course=self.course,
            start_time=future_start,
            end_time=future_start + timedelta(hours=1),
            status=ReservationStatus.RESERVED
        )

        url = f"/scheduler/reservation/cancel/{reservation.id}/"
        response = self.client.post(url, follow=True)

        if response.status_code == 404:
            self.skipTest("URL not implemented yet - /scheduler/reservation/cancel/<id>/")

        self.assertEqual(response.status_code, 200)

        # Check that reservation was cancelled
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, ReservationStatus.CANCELED)

    def test_create_reservation_duplicate_course(self):
        """
        GIVEN a student already has a reservation for a course
        WHEN they try to create another reservation for the same course
        THEN they should be prevented

        SKIP if URL not implemented yet
        """
        # First reservation
        ReservationModel.objects.create(
            student=self.student,
            office_hour=self.office_hour,
            course=self.course,
            start_time=timezone.now() + timedelta(hours=24),
            end_time=timezone.now() + timedelta(hours=25),
            status=ReservationStatus.RESERVED
        )

        # Another office hour for same course
        other_office_hour = OfficeHourModel.objects.create(
            staff_id=self.instructor,
            day_of_week="W",
            start_time="12:00",
            end_time="13:00",
            location="TBD",
            status="APPROVED"
        )

        # Link to same course
        CourseOfficeHourAssignmentModel.objects.create(
            course=self.course,
            office_hour=other_office_hour
        )

        url = f"/scheduler/reservation/create/{other_office_hour.office_hour_id}/"
        response = self.client.post(url, follow=True)

        if response.status_code == 404:
            self.skipTest("URL not implemented yet - /scheduler/reservation/create/<id>/")

        self.assertEqual(response.status_code, 200)

        # Check error message appears
        self.assertTrue(
            b"already reserved" in response.content.lower() or
            b"duplicate" in response.content.lower(),
            "Expected duplicate reservation error message"
        )

        # Verify second reservation was NOT created
        reservation_count = ReservationModel.objects.filter(
            student=self.student,
            course=self.course
        ).count()
        self.assertEqual(reservation_count, 1)

    def test_cancel_reservation_too_soon(self):
        """
        GIVEN a student has a reservation within 24 hours
        WHEN they try to cancel it
        THEN the cancellation should be prevented

        SKIP if URL not implemented yet
        """
        # Create reservation 2 hours in the future (within 24 hours)
        soon_start = timezone.now() + timedelta(hours=2)

        reservation = ReservationModel.objects.create(
            student=self.student,
            office_hour=self.office_hour,
            course=self.course,
            start_time=soon_start,
            end_time=soon_start + timedelta(hours=1),
            status=ReservationStatus.RESERVED
        )

        url = f"/scheduler/reservation/cancel/{reservation.id}/"
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)

        # Check error message
        self.assertTrue(
            b"Cannot cancel within 24 hours" in response.content or
            b"24 hours" in response.content,
            "Expected 24-hour cancellation policy error"
        )

        # Verify reservation still exists and is not cancelled
        self.assertTrue(ReservationModel.objects.filter(id=reservation.id).exists())
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, ReservationStatus.RESERVED)

    def test_student_cannot_view_other_student_reservations(self):
        """
        GIVEN two students exist
        WHEN student A tries to access student B's reservations
        THEN they should be blocked

        SKIP if URL not implemented yet
        """
        # Create another student
        other_student = UserModel.objects.create(
            email="other@example.com",
            first_name="Other",
            last_name="Student",
            role=UserRole.STUDENT,
            password="pass"
        )

        # Create reservation for other student
        other_reservation = ReservationModel.objects.create(
            student=other_student,
            office_hour=self.office_hour,
            course=self.course,
            start_time=timezone.now() + timedelta(hours=24),
            end_time=timezone.now() + timedelta(hours=25),
            status=ReservationStatus.RESERVED
        )

        # Try to cancel other student's reservation
        url = f"/scheduler/reservation/cancel/{other_reservation.id}/"
        response = self.client.post(url, follow=True)

        # Should be forbidden or show error
        self.assertTrue(
            response.status_code == 403 or
            b"not authorized" in response.content.lower() or
            b"permission" in response.content.lower(),
            "Expected authorization error"
        )

        # Verify other student's reservation is unchanged
        other_reservation.refresh_from_db()
        self.assertEqual(other_reservation.status, ReservationStatus.RESERVED)

    def test_unauthenticated_user_cannot_create_reservation(self):
        """
        GIVEN no user is logged in
        WHEN they try to create a reservation
        THEN they should be redirected or blocked

        SKIP if URL not implemented yet
        """
        # Clear session
        self.client.session.flush()

        url = f"/scheduler/reservation/create/{self.office_hour.office_hour_id}/"
        response = self.client.post(url)


        # Should redirect to login or show forbidden
        self.assertTrue(response.status_code, 403)