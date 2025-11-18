from django.test import TestCase, Client
from django.contrib.auth import get_user_model
import json

User = get_user_model()

class TestInstructorEditStuInfo(TestCase):

    def post_update(self, data):
        return self.client.post(
            self.edit_url,
            data=json.dumps(data),
            content_type="application/json"
        )

    def setUp(self):
        self.client = Client()

        # Create an instructor (allowed user)
        self.instructor = User.objects.create_user(
            email="instructor@uwm.edu",
            password="123",
            role="instructor"
        )

        # Create the student to edit
        self.student = User.objects.create_user(
            email="student@uwm.edu",
            first_name="first",
            last_name="last",
            password="123",
            role="student"
        )

        self.edit_url = f"/scheduler/instructor/edit/{self.student.id}/"

    # ACCEPTANCE CRITERIA 1

    def test_editName(self):

        self.client.login(email="instructor@uwm.edu", password="123")

        updated_data = {
            "first_name": "NewFirst",
            "last_name": "NewLast",
            "email": self.student.email
        }

        response = self.post_update(updated_data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status").lower())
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

        response = self.post_update(updated_data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status").lower())
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "UpdatedOnlyFirst")
        self.assertEqual(self.student.last_name, "last")

    # ACCEPTANCE CRITERIA 2

    def test_invalidEmail(self):

        self.client.login(email="instructor@uwm.edu", password="123")

        invalid_data = {
            "first_name": "NewFirst2",
            "last_name": "NewLast2",
            "email": "invalid_email"
        }

        response = self.post_update(invalid_data)
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json().get("status").lower())
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student@uwm.edu")

    def test_emptyEmail(self):
        self.client.login(email="instructor@uwm.edu", password="123")

        invalid_data = {
            "first_name": "Test",
            "last_name": "User",
            "email": ""
        }

        response = self.post_update(invalid_data)
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json().get("status").lower())
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student@uwm.edu")