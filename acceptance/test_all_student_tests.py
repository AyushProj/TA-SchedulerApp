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
            role="student",
            password="gibberish",
        )
        self.client.login(email="student@example.com", password="password123")
        # self.assertEqual(response.status_code, 302)

        self.course = CourseModel.objects.create(
            id="001",
            course_code="10101",
            course_name="CSC",
            section="101",
            instructor="TBD",
        )
        #this would also be a User Object
        self.Instructor = User.objects.create(
            email="professor@example.com",
            password="the Instructor",
            role="Instructor"
        )

        #we dont have one for course...
        #self.course.students.add(self.student)

        #move this up as well since this should be in the setup..
        self.office_hour = OfficeHour.objects.create(
            instructor_id=self.Instructor.id,
            course_id=self.course,
            day_of_week="W",
            start_time="2025-11-20T10:00:00Z",
            end_time="2025-11-20T11:00:00Z",
            location="TbD",
            status = "PENDING"
        )

    def test_view_meetings(self):


        url = reverse("Instructor_availability", args=[self.Instructor.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "the Instructor")
        self.assertContains(response, "2025-11-20T10:00:00Z")

        pass

    def test_no_availability(self):
        resp = self.client.get("/InstructorAvailability/?Instructor={self.Instructor_id}", follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "No available meeting times")

    #you gotta use the new office hour object u created here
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
        self.assertEqual(self.office_hour.status, "Reserved")



    def test_cancel_reservation(self):
        reservation = Reservation.objects.create(student=self.student, OfficeHours=self.OfficeHours)
        url = reverse("cancel_reservation", args=[reservation.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reservation cancelled")

        # Time slot freed up
        self.office_hour.refresh_from_db()
        #there is not is_reserved...
        #self.assertFalse(self.OfficeHours.is_reserved)
        self.assertEqual(self.office_hour.)


    def test_create_reservation_duplicate_course(self):
        # First reservation
        Reservation.objects.create(student=self.student, OfficeHours=self.OfficeHours)

        # Another slot for same course
        other_slot = Reservation.objects.create(
            instructor_id=self.instructor,
            course_id=self.course,
            day_of_week="W",
            start_time="2025-11-21T10:00:00Z",
            end_time="2025-11-21T11:00:00Z",
            is_reserved=True,
        )

        url = reverse("reservation_create", args=[other_slot.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You already reserved a time slot for this course.")
        self.assertFalse(
            Reservation.objects.filter(student=self.student, OfficeHours=other_slot).exists()
        )

    def test_cancel_reservation_too_soon(self):
        late_officehoursid = create_OfficeHours_return_tid(self.course_id, self.Instructor_id, reserved=True, start_time="soon")
        late_reservation_id = create_reservation_return_rid(self.student_id, late_tid)
        resp = self.client.post(self.url, {"reservation": late_reservation_id}, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Cannot cancel within 24 hours of meeting")
        self.assertTrue(Reservation.objects.filter(id=late_reservation_id).exists())
