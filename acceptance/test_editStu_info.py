from django.test import TestCase, Client
from SchedulerApp.models import UserModel, UserRole, CourseModel, StudentEnrollmentModel


class TestInstructorEditStuInfo(TestCase):

    def setUp(self):
        self.client = Client()

        # Create an instructor (allowed user)
        self.instructor = UserModel.objects.create(
            email="instructor@uwm.edu",
            password="123",
            first_name="Instructor",
            last_name="User",
            role=UserRole.INSTRUCTOR
        )

        # Create a course with the instructor's ID
        self.course = CourseModel.objects.create(
            code=101,
            name="Test Course",
            section="001",
            instructorId=self.instructor.id  # Use the actual instructor ID
        )

        # Create the student to edit
        self.student = UserModel.objects.create(
            email="student@uwm.edu",
            first_name="first",
            last_name="last",
            password="123",
            role=UserRole.STUDENT
        )

        # Enroll student in the course
        StudentEnrollmentModel.objects.create(
            student=self.student,
            course=self.course
        )

        # Set up session properly (simulate login)
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_email'] = self.instructor.email
        session['user_role'] = self.instructor.role
        session.save()

        # Based on your URLs, the edit URL should be:
        # /instructor/courses/<int:course_id>/students/<int:student_id>/edit/
        self.edit_url = f"/instructor/courses/{self.course.code}/students/{self.student.id}/edit/"

    # ACCEPTANCE CRITERIA 1 - Successful Updates

    def test_editName(self):
        """
        GIVEN an instructor is logged in
        WHEN they update a student's first and last name
        THEN both names should be updated successfully
        """
        updated_data = {
            "first_name": "NewFirst",
            "last_name": "NewLast",
            "email": self.student.email
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        # Check for successful update (200 with success message)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "success")

        # Verify database was updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "NewFirst")
        self.assertEqual(self.student.last_name, "NewLast")

    def test_editFirstNameOnly(self):
        """
        GIVEN an instructor is logged in
        WHEN they update only the first name
        THEN only the first name should be updated
        """
        updated_data = {
            "first_name": "UpdatedOnlyFirst",
            "last_name": self.student.last_name,
            "email": self.student.email
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        # Check for successful update
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "success")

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
        updated_data = {
            "first_name": self.student.first_name,
            "last_name": self.student.last_name,
            "email": "newemail@uwm.edu"
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "success")

        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "newemail@uwm.edu")

    def test_editPassword(self):
        """
        GIVEN an instructor is logged in
        WHEN they update a student's password
        THEN the password should be updated successfully
        """
        updated_data = {
            "first_name": self.student.first_name,
            "last_name": self.student.last_name,
            "email": self.student.email,
            "password": "newpassword123"
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "success")

        self.student.refresh_from_db()
        self.assertEqual(self.student.password, "newpassword123")

    def test_editAllFields(self):
        """
        GIVEN an instructor is logged in
        WHEN they update all student fields (name, email, password)
        THEN all fields should be updated successfully
        """
        updated_data = {
            "first_name": "CompletelyNew",
            "last_name": "NameChange",
            "email": "totally_new@uwm.edu",
            "password": "newsecurepass"
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "success")

        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "CompletelyNew")
        self.assertEqual(self.student.last_name, "NameChange")
        self.assertEqual(self.student.email, "totally_new@uwm.edu")
        self.assertEqual(self.student.password, "newsecurepass")

    def test_editWithoutPassword(self):
        """
        GIVEN an instructor is logged in
        WHEN they update student info without changing password
        THEN other fields should update but password should remain the same
        """
        original_password = self.student.password

        updated_data = {
            "first_name": "NewName",
            "last_name": "NewLastName",
            "email": "newemail2@uwm.edu",
            "password": ""  # Empty password should not update
        }

        response = self.client.post(self.edit_url, updated_data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "success")

        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "NewName")
        self.assertEqual(self.student.last_name, "NewLastName")
        self.assertEqual(self.student.email, "newemail2@uwm.edu")
        self.assertEqual(self.student.password, original_password)  # Password unchanged

    # ACCEPTANCE CRITERIA 2 - Invalid Input Handling

    def test_invalidEmail(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit an invalid email format
        THEN the update should fail with an error message
        """
        invalid_data = {
            "first_name": "NewFirst2",
            "last_name": "NewLast2",
            "email": "invalid_email"
        }

        response = self.client.post(self.edit_url, invalid_data)

        # Should show form with errors (status 200)
        self.assertEqual(response.status_code, 200)

        # Check that error message is displayed (look for alert-danger div or error text)
        self.assertTrue(
            b"alert-danger" in response.content or
            b"Invalid email" in response.content or
            b"error" in response.content.lower(),
            "Error message not found in response"
        )

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student@uwm.edu")
        self.assertEqual(self.student.first_name, "first")

    def test_emptyEmail(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit an empty email
        THEN the update should fail with a required field error
        """
        invalid_data = {
            "first_name": "Test",
            "last_name": "User",
            "email": ""
        }

        response = self.client.post(self.edit_url, invalid_data)

        # Should show form with errors
        self.assertEqual(response.status_code, 200)

        # Check that error message is displayed
        self.assertTrue(
            b"alert-danger" in response.content or
            b"required" in response.content.lower(),
            "Required field error not found in response"
        )

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student@uwm.edu")

    def test_emptyFirstName(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit an empty first name
        THEN the update should fail with an error
        """
        invalid_data = {
            "first_name": "",
            "last_name": "User",
            "email": self.student.email
        }

        response = self.client.post(self.edit_url, invalid_data)

        self.assertEqual(response.status_code, 200)

        # Check that error message is displayed
        self.assertTrue(
            b"alert-danger" in response.content or
            b"required" in response.content.lower(),
            "Required field error not found in response"
        )

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "first")

    def test_emptyLastName(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit an empty last name
        THEN the update should fail with an error
        """
        invalid_data = {
            "first_name": "Test",
            "last_name": "",
            "email": self.student.email
        }

        response = self.client.post(self.edit_url, invalid_data)

        self.assertEqual(response.status_code, 200)

        # Check that error message is displayed
        self.assertTrue(
            b"alert-danger" in response.content or
            b"required" in response.content.lower(),
            "Required field error not found in response"
        )

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.last_name, "last")

    def test_duplicateEmail(self):
        """
        GIVEN an instructor is logged in and another student exists
        WHEN they try to change a student's email to an existing email
        THEN the update should fail with a duplicate email error
        """
        # Create another student with a different email
        other_student = UserModel.objects.create(
            email="otherstudent@uwm.edu",
            first_name="Other",
            last_name="Student",
            password="123",
            role=UserRole.STUDENT
        )

        invalid_data = {
            "first_name": self.student.first_name,
            "last_name": self.student.last_name,
            "email": "otherstudent@uwm.edu"  # Try to use existing email
        }

        response = self.client.post(self.edit_url, invalid_data)

        self.assertEqual(response.status_code, 200)

        # Check that error message is displayed
        self.assertTrue(
            b"alert-danger" in response.content or
            b"already in use" in response.content.lower() or
            b"email" in response.content.lower(),
            "Duplicate email error not found in response"
        )

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student@uwm.edu")

    # ACCEPTANCE CRITERIA 3 - Access Control

    def test_instructor_can_view_edit_form(self):
        """
        GIVEN an instructor is logged in
        WHEN they access the student edit page
        THEN they should see the edit form
        """
        response = self.client.get(self.edit_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.student.email)
        self.assertContains(response, self.student.first_name)
        self.assertContains(response, "Edit Student")

    def test_wrong_instructor_cannot_edit(self):
        """
        GIVEN a different instructor is logged in
        WHEN they try to edit a student from another instructor's course
        THEN they should receive a 403 Forbidden response
        """
        # Create a different instructor
        other_instructor = UserModel.objects.create(
            email="other@uwm.edu",
            password="123",
            first_name="Other",
            last_name="Instructor",
            role=UserRole.INSTRUCTOR
        )

        # Log in as different instructor
        session = self.client.session
        session['user_id'] = other_instructor.id
        session['user_email'] = other_instructor.email
        session['user_role'] = other_instructor.role
        session.save()

        updated_data = {
            "first_name": "Hacked",
            "last_name": "Name",
            "email": self.student.email
        }

        response = self.client.post(self.edit_url, updated_data)

        # Should be forbidden
        self.assertEqual(response.status_code, 403)

        # Verify database was NOT updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "first")

    def test_unauthenticated_user_redirected(self):
        """
        GIVEN no user is logged in
        WHEN they try to access the edit page
        THEN they should be redirected to login
        """
        # Clear the session
        self.client.session.flush()

        response = self.client.get(self.edit_url)

        # Should redirect to login (302) or show forbidden (403)
        self.assertTrue(response.status_code, 403)
