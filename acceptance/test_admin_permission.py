from django.test import TestCase, Client
from SchedulerApp.models import UserModel, UserRole


class EditStaffAccountAcceptanceTest(TestCase):
    def setUp(self):
        self.client = Client()

        # Create an admin user
        self.admin = UserModel.objects.create(
            email="admin@example.com",
            password="adminpass",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )

        # Create a TA user
        self.ta = UserModel.objects.create(
            email="ta@example.com",
            password="tapass",
            first_name="TA",
            last_name="User",
            role=UserRole.TA
        )

        # TA to be used in edit
        self.target_ta = UserModel.objects.create(
            email="ta2@example.com",
            password="tapass2",
            first_name="Target",
            last_name="TA",
            role=UserRole.TA
        )

    def test_non_admin_cant_edit(self):
        # GIVEN a user is not logged in as an Administrator
        # WHEN they go to the account page
        # THEN they should not see or access edit options

        self.client.login(email="ta@example.com", password="tapass")  # logs in as TA
        response = self.client.get("/scheduler/admin/user/")
        # SHOULD return 403 (Forbidden) or 404 as it's a TA not an admin
        self.assertIn(response.status_code, [403, 404])

        edit_url = f"/scheduler/admin/user/{self.target_ta.id}/edit/"
        edit_response = self.client.get(edit_url)

        # Making sure that status code gives error
        self.assertIn(edit_response.status_code, [403, 404])

    def test_admin_cant_update_with_invalid_data(self):
        # GIVEN a user is logged in as an Administrator
        # WHEN they try to update a staff account with invalid data
        # THEN the update should fail and show an error message

        self.client.login(email="admin@example.com", password="adminpass")

        edit_url = f"/scheduler/admin/user/{self.target_ta.id}/edit/"
        invalid_data = {
            "email": "wrongEmail",  # Invalid email format
            "first_name": "firstName",
            "last_name": "lastName"
        }

        response = self.client.post(edit_url, invalid_data)

        # Should return 200 (form re-rendered with errors) or 400 (bad request)
        self.assertIn(response.status_code, [200, 400])

        # Check for error in response
        self.assertContains(
            response,
            "error",
            msg_prefix="Should show error message for invalid data",
            status_code=response.status_code
        )

    def test_admin_can_update_with_valid_data(self):
        # GIVEN a user is logged in as an Administrator
        # WHEN the admin submits valid updated data
        # THEN the update should succeed

        self.client.login(email="admin@example.com", password="adminpass")

        edit_url = f"/scheduler/admin/user/{self.target_ta.id}/edit/"

        valid_data = {
            "email": "updated_ta@example.com",
            "first_name": "UpdatedFirst",
            "last_name": "UpdatedLast"
        }

        response = self.client.post(edit_url, valid_data, follow=True)

        # Check if it redirects (status 200 after following redirect)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            response.redirect_chain,
            "Should redirect after successful update for valid data"
        )

        # Refresh from database
        self.target_ta.refresh_from_db()

        # Check that fields were updated
        self.assertEqual(self.target_ta.email, "updated_ta@example.com")
        self.assertEqual(self.target_ta.first_name, "UpdatedFirst")
        self.assertEqual(self.target_ta.last_name, "UpdatedLast")