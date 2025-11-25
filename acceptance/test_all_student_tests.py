from django.test import TestCase
from django.urls import reverse
from SchedulerApp.models import User, CourseModel, OfficeHourModel, Reservation, UserRole, ReservationStatus
from django.utils import timezone
from datetime import timedelta
# from SchedulerApp.models import Course   # ← when you create it


class StudentActions(TestCase):

    def setUp(self):
        self.student = User.objects.create(
            email="student@example.com",
            first_name="Student",
            last_name="Student",
            role=UserRole.STUDENT,
            password="gibberish",
        )
        # self.assertEqual(response.status_code, 302)

        #this would also be a User Object
        self.instructor = User.objects.create(
            email="professor@example.com",
            first_name="Professor",
            last_name="Professor",
            role=UserRole.INSTRUCTOR,
            password="instructor"
        )

        self.course = CourseModel.objects.create(
            code=101,
            name="CSC",
            section="101",
            instructorId=self.instructor.id,
        )

        self.office_hour = OfficeHourModel.objects.create(
            staff_id=self.instructor.id,
            course_id=self.course.code,
            day_of_week="W",
            start_time="10:00",
            end_time="11:00",
            location="TBD",
            status="PENDING"
        )

        self.client.login(email="student@example.com", password="gibberish")

    def test_view_meetings(self):


        url = reverse("Instructor_availability", args=[self.instructor.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "instructor")
        self.assertContains(response, "10:00")

    def test_no_availability(self):
        OfficeHourModel.objects.all().delete()

        resp = self.client.get("/InstructorAvailability/?Instructor={self.Instructor_id}", follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "No available meeting times")

    def test_create_reservation(self):
        url = reverse("create_reservation", args=[self.office_hour.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reservation confirmed")

        self.assertTrue(
            Reservation.objects.filter(student=self.student, office_hour=self.office_hour).exists()
        )
        # Check that OfficeHours is now reserved
        self.office_hour.refresh_from_db()
        self.assertEqual(self.office_hour.status, ReservationStatus.RESERVED)



    def test_cancel_reservation(self):
        reservation = Reservation.objects.create(
            student=self.student,
            office_hour=self.office_hour,
            start_time=timezone.now(),
            end_time=timezone.now() + timedelta(hours=1),
            status=ReservationStatus.RESERVED
        )

        url = reverse("cancel_reservation", args=[reservation.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reservation cancelled")

        # Time slot freed up
        self.office_hour.refresh_from_db()
        self.assertEqual(self.office_hour.status, "PENDING")


    def test_create_reservation_duplicate_course(self):
        # First reservation
        Reservation.objects.create(
            student=self.student,
            office_hour=self.office_hour,
            start_time=timezone.now(),
            end_time=timezone.now() + timedelta(hours=1),
            status=ReservationStatus.RESERVED
        )

        # Another slot for same course
        other_slot = OfficeHourModel.objects.create(
            staff_id=self.instructor.id,
            course_id=self.course.code,
            day_of_week="W",
            start_time="12:00",
            end_time="13:00",
            location="TBD",
            status="PENDING"
        )

        url = reverse("reservation_create", args=[other_slot.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You already reserved a time slot for this course.")

        self.assertFalse(
            Reservation.objects.filter(student=self.student, OfficeHours=other_slot).exists()
        )

    def test_cancel_reservation_too_soon(self):
        soon_start = timezone.now() + timedelta(hours=2)

        office_hour_soon = OfficeHourModel.objects.create(
            staff_id=self.instructor.id,
            course_id=self.course.code,
            day_of_week="W",
            start_time=soon_start.time(),
            end_time=(soon_start + timedelta(hours=1)).time(),
            location="TBD",
            status="RESERVED"
        )

        reservation = Reservation.objects.create(
            student=self.student,
            office_hour=office_hour_soon,
            start_time=soon_start,
            end_time=soon_start + timedelta(hours=1),
            status=ReservationStatus.RESERVED
        )

        url = reverse("cancel_reservation", args=[reservation.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cannot cancel within 24 hours of meeting")

        self.assertTrue(Reservation.objects.filter(id=reservation.id).exists())
