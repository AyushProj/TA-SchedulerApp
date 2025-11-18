from django.test import TestCase, Client
from django.contrib.auth import get_user_model
import json

User = get_user_model()

class EditStudentDataAcceptanceTest(TestCase):

    def setUp(self):
        self.client = Client()

        # Create instructor
        self.instructor = User.objects.create_user(
            email="instructor@uwm.edu",
            password="instructorpass",
            role="instructor"
        )

        # Create admin
        self.admin = User.objects.create_user(
            email="admin@uwm.edu",
            password="adminpass",
            role="admin"
        )

        # Create a normal TA
        self.ta = User.objects.create_user(
            email="ta@uwm.edu",
            password="tapass",
            role="TA"
        )

        # Create a student to be edited
        self.student = User.objects.create_user(
            email="student1@uwm.edu",
            first_name="notChange",
            last_name="notChange",
            role="student",
            password="studentpass"
        )

        self.edit_url = f"/scheduler/instructor/edit/{self.student.id}/"

    def test_non_instructor_cannot_edit(self):
        # GIVEN a user is NOT logged in as an instructor
        # WHEN they access the edit page
        # THEN they should not be able to see or use edit functionality

        self.client.login(email="ta@uwm.edu", password="tapass")
        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 404)

    def test_instructor_can_edit_valid_data(self):
        # GIVEN a user is logged in as an instructor
        # WHEN they submit valid updated student data
        # THEN the update should succeed

        self.client.login(email="instructor@uwm.edu", password="instructorpass")

        valid_data = {
            "email": "student1_updated@uwm.edu",
            "first_name": "firstName",
            "last_name": "lastName",
            "course": "CS361"
        }

        #json import is need since the post expects a json
        response = self.client.post(
            self.edit_url,
            data=json.dumps(valid_data),
            content_type="application/json",
            follow=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "success")

        # Check if student was updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student1_updated@uwm.edu")

    def test_instructor_edits_invalid_data(self):
        # GIVEN a user is logged in as an instructor
        # WHEN they submit invalid student data
        # THEN the update should fail and show an error

        self.client.login(email="instructor@uwm.edu", password="instructorpass")

        invalid_data = {
            "email": "wrongEmail",
            "first_name": "firstName",
            "last_name": "lastName",
            "course": "CS361"
        }

        response = self.client.post(
            self.edit_url,
            data=json.dumps(invalid_data),
            content_type="application/json",
            follow=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "error")

        # Invalid update should NOT change student email
        self.student.refresh_from_db()
        self.assertNotEqual(self.student.email, "wrongEmail")