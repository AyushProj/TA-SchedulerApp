from django.test import TestCase, Client
from SchedulerApp.models import UserModel, UserRole, CourseModel

#IMPORTANT
#going to change this to password change as we already tested these
class TestInstructorEditStuInfo(TestCase):

    def setUp(self):
        self.client = Client()

        # Create a course first
        self.course = CourseModel.objects.create(
            code=101,
            name="Test Course",
            section="001",
            instructorId=1
        )

        # Create an instructor (allowed user)
        self.instructor = UserModel.objects.create(
            email="instructor@uwm.edu",
            password="123",
            first_name="Instructor",
            last_name="User",
            role=UserRole.INSTRUCTOR
        )

        # Create the student to edit
        self.student = UserModel.objects.create(
            email="student@uwm.edu",
            first_name="first",
            last_name="last",
            password="123",
            role=UserRole.STUDENT
        )

        # Based on your URLs, the edit URL should be:
        # /instructor/courses/<int:course_id>/students/<int:student_id>/edit/
        self.edit_url = f"/instructor/courses/{self.course.code}/students/{self.student.id}/edit/"

    # ACCEPTANCE CRITERIA 1

    def test_editName(self):
        self.client.login(email="instructor@uwm.edu", password="123")

        updated_data = {
            "first_name": "NewFirst",
            "last_name": "NewLast",
            "email": self.student.email
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        # Check for successful update (either 200 or redirect)
        self.assertIn(response.status_code, [200, 302])

        # Verify database was updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "NewFirst")
        self.assertEqual(self.student.last_name, "NewLast")

    def test_editFirstNameOnly(self):
        self.client.login(email="instructor@uwm.edu", password="123")

        updated_data = {
            "first_name": "UpdatedOnlyFirst",
            "last_name": self.student.last_name,
            "email": self.student.email
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        # Check for successful update
        self.assertIn(response.status_code, [200, 302])

        # Verify database was updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "UpdatedOnlyFirst")
        self.assertEqual(self.student.last_name, "last")

    def test_editEmail(self):
        """
        GIVEN an instructor is logged in
        WHEN they update a student's email with a valid email
        THEN the email should be updated successfully
        """
        self.client.login(email="instructor@uwm.edu", password="123")

        updated_data = {
            "first_name": self.student.first_name,
            "last_name": self.student.last_name,
            "email": "newemail@uwm.edu"
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        self.assertIn(response.status_code, [200, 302])

        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "newemail@uwm.edu")

    # ACCEPTANCE CRITERIA 2

    def test_invalidEmail(self):
        self.client.login(email="instructor@uwm.edu", password="123")

        invalid_data = {
            "first_name": "NewFirst2",
            "last_name": "NewLast2",
            "email": "invalid_email"
        }

        response = self.client.post(self.edit_url, invalid_data)

        # Should show form with errors (status 200) or reject (400)
        self.assertEqual(response.status_code, 200)

        # Check that error message is displayed
        self.assertContains(response, "error", status_code=200)

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student@uwm.edu")
        self.assertEqual(self.student.first_name, "first")

    def test_emptyEmail(self):
        self.client.login(email="instructor@uwm.edu", password="123")

        invalid_data = {
            "first_name": "Test",
            "last_name": "User",
            "email": ""
        }

        response = self.client.post(self.edit_url, invalid_data)

        # Should show form with errors
        self.assertEqual(response.status_code, 200)

        # Check that error message is displayed
        self.assertContains(response, "required", status_code=200)

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student@uwm.edu")

    def test_emptyFirstName(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit an empty first name
        THEN the update should fail with an error
        """
        self.client.login(email="instructor@uwm.edu", password="123")

        invalid_data = {
            "first_name": "",
            "last_name": "User",
            "email": self.student.email
        }

        response = self.client.post(self.edit_url, invalid_data)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "required", status_code=200)

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "first")

    def test_instructor_can_view_edit_form(self):
        """
        GIVEN an instructor is logged in
        WHEN they access the student edit page
        THEN they should see the edit form
        """
        self.client.login(email="instructor@uwm.edu", password="123")

        response = self.client.get(self.edit_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.student.email)
        self.assertContains(response, self.student.first_name)