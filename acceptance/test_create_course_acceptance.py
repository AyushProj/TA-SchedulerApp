from django.test import TestCase
from SchedulerApp.models import UserModel, UserRole, CourseModel


class AdminCreateCourseAcceptanceTests(TestCase):
    def setUp(self):
        self.admin = UserModel.objects.create(
            email="admin@example.com",
            password="password123",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )
        self.client.login(email="admin@example.com", password="password123")

    def test_admin_can_create_course_with_valid_data(self):
        # GIVEN logged-in admin
        # WHEN they go to course creation page and submit valid data
        # THEN course is created and appears in course list

        url = "/admin/courses/create/"
        data = {
            "name": "Intro to Computer Science",
            "code": 101,  # Using integer to match your CourseModel
            "section": "001",
            "instructorId": self.admin.id,
            "description": "Intro course to Computer Science major",
        }

        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(CourseModel.objects.filter(code=101).exists())
        self.assertContains(response, "Intro to Computer Science")

    def test_admin_cannot_create_course_with_invalid_data(self):
        # GIVEN a logged-in admin
        # WHEN they submit empty/invalid fields
        # THEN nothing is added and they see feedback

        url = "/admin/courses/create/"
        data = {
            "name": "",  # Invalid input
            "code": "",  # Invalid input
            "section": "",
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(CourseModel.objects.exists())
        self.assertContains(response, "This field is required", status_code=200)

    def test_admin_cannot_create_duplicate_course(self):
        # GIVEN a course already exists
        # WHEN admin tries to create another course with the same code
        # THEN creation should fail with an error message

        CourseModel.objects.create(
            code=101,
            name="Intro to Computer Science",
            section="001",
            instructorId=self.admin.id
        )

        url = "/admin/courses/create/"
        data = {
            "name": "Intro to Computer Science",
            "code": 101,  # Duplicate code
            "section": "002",
            "instructorId": self.admin.id,
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 200)
        # Should only have one course with code 101
        self.assertEqual(CourseModel.objects.filter(code=101).count(), 1)
        self.assertContains(response, "already exists", status_code=200)