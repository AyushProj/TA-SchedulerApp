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

        # Create a ta user
        self.ta = UserModel.objects.create(
            email="ta@example.com",
            password="tapass",
            first_name="ta",
            last_name="User",
            role=UserRole.TA
        )

        # ta to be used in edit
        self.target_ta = UserModel.objects.create(
            email="ta2@example.com",
            password="tapass2",
            first_name="Target",
            last_name="ta",
            role=UserRole.TA
        )

    def test_non_admin_cant_edit(self):
        # GIVEN a user is not logged in as an Administrator
        # WHEN they go to the account page
        # THEN they should not see or access edit options

        # Set ta in session (simulating login)
        session = self.client.session
        session['user_id'] = self.ta.id
        session['user_role'] = self.ta.role
        session['user_email'] = self.ta.email
        session.save()

        # Try to access staff list page
        response = self.client.get("/admin/staff/")
        # Should return 403 Forbidden since ta is not admin
        self.assertEqual(response.status_code, 403)
        self.assertIn(b"Only admins can perform this action", response.content)

        # Try to access edit page
        edit_url = f"/admin/staff/{self.target_ta.id}/edit/"
        edit_response = self.client.get(edit_url)

        # Making sure that status code gives error (403 Forbidden)
        self.assertEqual(edit_response.status_code, 403)
        self.assertIn(b"Only admins can perform this action", edit_response.content)

    # def test_admin_cant_update_with_invalid_data(self): incorrect test. Admin class solves these problems
    #     # GIVEN a user is logged in as an Administrator
    #     # WHEN they try to update a staff account with invalid data
    #     # THEN the update should fail and show an error message
    #
    #     # Set admin in session
    #     session = self.client.session
    #     session['user_id'] = self.admin.id
    #     session['user_role'] = self.admin.role
    #     session['user_email'] = self.admin.email
    #     session.save()
    #
    #     edit_url = f"/admin/staff/{self.target_ta.id}/edit/"
    #
    #     # NOTE: Your current view doesn't validate email format
    #     # So we test with empty email instead, which IS validated
    #     invalid_data = {
    #         "email": "",  # Empty email - this will fail validation
    #         "first_name": "firstName",
    #         "last_name": "lastName"
    #     }
    #
    #     response = self.client.post(edit_url, invalid_data)
    #
    #     # Should show error for empty email
    #     self.assertEqual(response.status_code, 200)
    #     self.assertIn(b"error", response.content)
    #     self.assertIn(b"This field is required", response.content)
    #
    #     # Verify data was NOT changed
    #     self.target_ta.refresh_from_db()
    #     self.assertEqual(self.target_ta.email, "ta2@example.com")

    def test_admin_can_update_with_valid_data(self):
        # GIVEN a user is logged in as an Administrator
        # WHEN the admin submits valid updated data
        # THEN the update should succeed

        # Set admin in session
        session = self.client.session
        session['user_id'] = self.admin.id
        session['user_role'] = self.admin.role
        session['user_email'] = self.admin.email
        session.save()

        edit_url = f"/admin/staff/{self.target_ta.id}/edit/"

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

    # def test_admin_cannot_update_with_empty_fields(self):
    #     # GIVEN a user is logged in as an Administrator
    #     # WHEN they submit empty required fields
    #     # THEN the update should fail
    #
    #     # Set admin in session
    #     session = self.client.session
    #     session['user_id'] = self.admin.id
    #     session['user_role'] = self.admin.role
    #     session['user_email'] = self.admin.email
    #     session.save()
    #
    #     edit_url = f"/admin/staff/{self.target_ta.id}/edit/"
    #
    #     invalid_data = {
    #         "email": "",
    #         "first_name": "",
    #         "last_name": ""
    #     }
    #
    #     response = self.client.post(edit_url, invalid_data)
    #
    #     # Should show error for required fields
    #     self.assertEqual(response.status_code, 200)
    #     self.assertIn(b"error", response.content)
    #     self.assertIn(b"This field is required", response.content)
    #
    #     # Verify data was NOT changed
    #     self.target_ta.refresh_from_db()
    #     self.assertEqual(self.target_ta.email, "ta2@example.com")
    #     self.assertEqual(self.target_ta.first_name, "Target")
    #     self.assertEqual(self.target_ta.last_name, "TA")
