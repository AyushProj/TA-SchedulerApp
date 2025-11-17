from django.test import TestCase
from django.contrib.auth import get_user_model
# from SchedulerApp.models import Course   # ← when you create it

User = get_user_model()


class StudentActions(TestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            email="student@example.com",
            password="password123",
            is_staff=False,
            is_superuser=False,
        )
        self.client.login(email="student@example.com", password="password123")
        # self.assertEqual(response.status_code, 302)

        self.course = Course.objects.create(name="CSC101")
        self.faculty = Faculty.objects.create(
            email="professor@example.com",
            name="the faculty",
        )

        self.course.students.add(self.student)

    def test_view_meetings(self):
        timeslot = TimeSlot.objects.create(
            faculty=self.faculty,
            course=self.course,
            start_time="2025-11-20T10:00:00Z",
            end_time="2025-11-20T11:00:00Z",
            is_reserved=False,
        )

        url = reverse("faculty_availability", args=[self.faculty.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "the faculty")
        self.assertContains(response, "2025-11-20T10:00:00Z")

        pass

    def test_no_availability(self):
        resp = self.client.get("/facultyAvailability/?faculty={self.faculty_id}", follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "No available meeting times")

    def test_create_reservation(self):
        url = reverse("create_reservation", args=[self.timeslot.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reservation confirmed")
        self.assertTrue(
            Reservation.objects.filter(student=self.student, timeslot=self.timeslot).exists()
        )
        # Check that timeslot is now reserved
        self.timeslot.refresh_from_db()
        self.assertTrue(self.timeslot.is_reserved)

        pass


    def test_cancel_reservation(self):
        reservation = Reservation.objects.create(student=self.student, timeslot=self.timeslot)
        url = reverse("cancel_reservation", args=[reservation.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reservation cancelled")

        # Time slot freed up
        self.timeslot.refresh()
        self.assertFalse(self.timeslot.is_reserved)

        pass

    def test_create_reservation_duplicate_course(self):
        # First reservation
        Reservation.objects.create(student=self.student, timeslot=self.timeslot)

        # Another slot for same course
        other_slot = TimeSlot.objects.create(
            course=self.course,
            start_time="2025-11-21T10:00:00Z",
            end_time="2025-11-21T11:00:00Z",
            is_reserved=False,
        )

        url = reverse("reservation_create", args=[other_slot.id])
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You already reserved a time slot for this course.")
        self.assertFalse(
            Reservation.objects.filter(student=self.student, timeslot=other_slot).exists()
        )

    def test_cancel_reservation_too_soon(self):
        late_tid = create_timeslot_return_tid(self.course_id, self.faculty_id, reserved=True, start_time="soon")
        late_reservation_id = create_reservation_return_rid(self.student_id, late_tid)

        resp = self.client.post(self.url, {"reservation": late_reservation_id}, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Cannot cancel within 24 hours of meeting")
        self.assertTrue(Reservation.objects.filter(id=late_reservation_id).exists())
