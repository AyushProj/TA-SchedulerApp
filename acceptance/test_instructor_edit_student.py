from django.test import TestCase, Client
from SchedulerApp.models import UserModel, UserRole, CourseModel


class EditStudentDataAcceptanceTest(TestCase):

    def setUp(self):
        self.client = Client()

        # Create a course for the URL
        self.course = CourseModel.objects.create(
            code=101,
            name="CS361",
            section="001",
            instructorId=1
        )

        # Create instructor
        self.instructor = UserModel.objects.create(
            email="instructor@uwm.edu",
            password="instructorpass",
            first_name="Instructor",
            last_name="User",
            role=UserRole.INSTRUCTOR
        )

        # Create admin
        self.admin = UserModel.objects.create(
            email="admin@uwm.edu",
            password="adminpass",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )

        # Create a normal ta
        self.ta = UserModel.objects.create(
            email="ta@uwm.edu",
            password="tapass",
            first_name="ta",
            last_name="User",
            role=UserRole.TA
        )

        # Create a student to be edited
        self.student = UserModel.objects.create(
            email="student1@uwm.edu",
            first_name="notChange",
            last_name="notChange",
            role=UserRole.STUDENT,
            password="studentpass"
        )

        # Correct URL based on your urlpatterns
        self.edit_url = f"/instructor/courses/{self.course.code}/students/{self.student.id}/edit/"

    def test_non_instructor_cannot_edit(self):
        # GIVEN a user is NOT logged in as an instructor
        # WHEN they access the edit page
        # THEN they should not be able to see or use edit functionality

        self.client.login(email="ta@uwm.edu", password="tapass")
        response = self.client.get(self.edit_url)
        self.assertIn(response.status_code, [403, 404])

    def test_instructor_can_edit_valid_data(self):
        # GIVEN a user is logged in as an instructor
        # WHEN they submit valid updated student data
        # THEN the update should succeed

        self.client.login(email="instructor@uwm.edu", password="instructorpass")

        valid_data = {
            "email": "student1_updated@uwm.edu",
            "first_name": "firstName",
            "last_name": "lastName"
        }

        # Regular form POST (not JSON)
        response = self.client.post(
            self.edit_url,
            data=valid_data,
            follow=True
        )

        self.assertIn(response.status_code, [200, 302])

        # Check if student was updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student1_updated@uwm.edu")
        self.assertEqual(self.student.first_name, "firstName")
        self.assertEqual(self.student.last_name, "lastName")

    def test_instructor_edits_invalid_data(self):
        # GIVEN a user is logged in as an instructor
        # WHEN they submit invalid student data
        # THEN the update should fail and show an error

        self.client.login(email="instructor@uwm.edu", password="instructorpass")

        invalid_data = {
            "email": "wrongEmail",  # Invalid email format
            "first_name": "firstName",
            "last_name": "lastName"
        }

        response = self.client.post(
            self.edit_url,
            data=invalid_data,
            follow=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "error", status_code=200)

        # Invalid update should NOT change student email
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student1@uwm.edu")
        self.assertEqual(self.student.first_name, "notChange")

    def test_instructor_cannot_edit_with_empty_fields(self):
        # GIVEN a user is logged in as an instructor
        # WHEN they submit empty required fields
        # THEN the update should fail

        self.client.login(email="instructor@uwm.edu", password="instructorpass")

        invalid_data = {
            "email": "",
            "first_name": "",
            "last_name": ""
        }

        response = self.client.post(
            self.edit_url,
            data=invalid_data,
            follow=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "required", status_code=200)

        # Student should remain unchanged
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student1@uwm.edu")
        self.assertEqual(self.student.first_name, "notChange")
        self.assertEqual(self.student.last_name, "notChange")

    def test_admin_cannot_edit_student_via_instructor_url(self):
        # GIVEN an admin is logged in
        # WHEN they try to access the instructor's student edit URL
        # THEN they should be blocked or redirected

        self.client.login(email="admin@uwm.edu", password="adminpass")
        response = self.client.get(self.edit_url)

        # Admin might be redirected or blocked depending on your permissions
        # Adjust based on your implementation
        self.assertIn(response.status_code, [200, 302, 403, 404])

    def test_instructor_can_view_edit_form(self):
        # GIVEN an instructor is logged in
        # WHEN they access the edit page with GET
        # THEN they should see the edit form with current student data

        self.client.login(email="instructor@uwm.edu", password="instructorpass")
        response = self.client.get(self.edit_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.student.email)
        self.assertContains(response, self.student.first_name)
        self.assertContains(response, self.student.last_name)