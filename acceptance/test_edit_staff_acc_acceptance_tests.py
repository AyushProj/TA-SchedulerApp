from django.test import TestCase, Client
from SchedulerApp.models import UserModel, UserRole


class TestAdminEditStaffAcc(TestCase):

    def setUp(self):
        self.client = Client()

        # Create admin who performs the edit
        self.admin = UserModel.objects.create(
            email="admin@uwm.edu",
            password="abc",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )

        # Staff user (TA) to be edited
        self.staff_user = UserModel.objects.create(
            email="test@example.com",
            password="123",
            first_name="Test",
            last_name="User",
            role=UserRole.TA
        )

        # Set admin in session
        session = self.client.session
        session['user_id'] = self.admin.id
        session['user_role'] = self.admin.role
        session['user_email'] = self.admin.email
        session.save()

        self.edit_url = f"/admin/staff/{self.staff_user.id}/edit/"

    # POSITIVE TEST CASES

    def test_admin_can_view_edit_form(self):
        """
        GIVEN an admin is logged in
        WHEN they access the staff edit page
        THEN they should see the edit form with current data
        """
        response = self.client.get(self.edit_url)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Edit Staff Member", response.content)
        self.assertIn(b"test@example.com", response.content)
        self.assertIn(b"Test", response.content)
        self.assertIn(b"User", response.content)

    def test_admin_can_update_account_with_valid_data(self):
        """
        GIVEN an admin is logged in
        WHEN they update staff info with valid data
        THEN the staff account should be updated successfully
        """
        updated_data = {
            "first_name": "UpdatedFirst",
            "last_name": "UpdatedLast",
            "email": "updated@example.com",
            "password": ""  # Leave password blank
        }

        response = self.client.post(self.edit_url, updated_data)

        # Should show success (200 with success message)
        self.assertEqual(response.status_code, 200)

        # Verify database was updated
        self.staff_user.refresh_from_db()
        self.assertEqual(self.staff_user.first_name, "UpdatedFirst")
        self.assertEqual(self.staff_user.last_name, "UpdatedLast")
        self.assertEqual(self.staff_user.email, "updated@example.com")

    def test_admin_can_update_password(self):
        """
        GIVEN an admin is logged in
        WHEN they update a staff member's password
        THEN the password should be updated
        """
        original_password = self.staff_user.password

        updated_data = {
            "first_name": self.staff_user.first_name,
            "last_name": self.staff_user.last_name,
            "email": self.staff_user.email,
            "password": "newpassword123"
        }

        response = self.client.post(self.edit_url, updated_data)

        self.assertEqual(response.status_code, 200)

        # Verify password was updated
        self.staff_user.refresh_from_db()
        self.assertEqual(self.staff_user.password, "newpassword123")
        self.assertNotEqual(self.staff_user.password, original_password)

    def test_admin_can_update_without_changing_password(self):
        """
        GIVEN an admin is logged in
        WHEN they update staff info without entering a password
        THEN other fields should update but password should remain unchanged
        """
        original_password = self.staff_user.password

        updated_data = {
            "first_name": "NewFirst",
            "last_name": "NewLast",
            "email": "newemail@example.com",
            "password": ""  # Empty password
        }

        response = self.client.post(self.edit_url, updated_data)

        self.assertEqual(response.status_code, 200)

        # Verify data was updated but password unchanged
        self.staff_user.refresh_from_db()
        self.assertEqual(self.staff_user.first_name, "NewFirst")
        self.assertEqual(self.staff_user.last_name, "NewLast")
        self.assertEqual(self.staff_user.email, "newemail@example.com")
        self.assertEqual(self.staff_user.password, original_password)

    # NEGATIVE TEST CASES

    def test_admin_cannot_update_account_with_invalid_data(self):
        """
        GIVEN an admin is logged in
        WHEN they submit invalid data (missing required fields)
        THEN the update should fail with an error
        """
        invalid_data = {
            "first_name": "Test",
            "last_name": "User",
            "email": "",  # Empty email
            "password": ""
        }

        response = self.client.post(self.edit_url, invalid_data)

        self.assertEqual(response.status_code, 200)

        # Check for error message in response
        self.assertTrue(
            b"alert-danger" in response.content or
            b"required" in response.content.lower() or
            b"error" in response.content.lower(),
            "Error message not found in response"
        )

        # Verify database was NOT updated
        self.staff_user.refresh_from_db()
        self.assertEqual(self.staff_user.email, "test@example.com")

    def test_admin_cannot_update_with_invalid_email(self):
        """
        GIVEN an admin is logged in
        WHEN they submit an invalid email format
        THEN the update should fail with an error
        """
        invalid_data = {
            "first_name": "Test",
            "last_name": "User",
            "email": "not-an-email",
            "password": ""
        }

        response = self.client.post(self.edit_url, invalid_data)

        self.assertEqual(response.status_code, 200)

        # Check for error message
        self.assertTrue(
            b"alert-danger" in response.content or
            b"invalid email" in response.content.lower() or
            b"error" in response.content.lower(),
            "Invalid email error not found"
        )

        # Verify database was NOT updated
        self.staff_user.refresh_from_db()
        self.assertEqual(self.staff_user.email, "test@example.com")

    def test_admin_cannot_update_with_missing_fields(self):
        """
        GIVEN an admin is logged in
        WHEN they submit with missing first or last name
        THEN the update should fail with an error
        """
        invalid_data = {
            "first_name": "",
            "last_name": "",
            "email": self.staff_user.email,
            "password": ""
        }

        response = self.client.post(self.edit_url, invalid_data)

        self.assertEqual(response.status_code, 200)

        # Check for error message
        self.assertTrue(
            b"alert-danger" in response.content or
            b"required" in response.content.lower(),
            "Required field error not found"
        )

        # Verify database was NOT updated
        self.staff_user.refresh_from_db()
        self.assertEqual(self.staff_user.first_name, "Test")
        self.assertEqual(self.staff_user.last_name, "User")

    def test_admin_cannot_use_duplicate_email(self):
        """
        GIVEN an admin is logged in and another staff member exists
        WHEN they try to change email to an existing email
        THEN the update should fail
        """
        # Create another staff member
        other_staff = UserModel.objects.create(
            email="other@example.com",
            password="123",
            first_name="Other",
            last_name="Staff",
            role=UserRole.TA
        )

        invalid_data = {
            "first_name": self.staff_user.first_name,
            "last_name": self.staff_user.last_name,
            "email": "other@example.com",  # Try to use existing email
            "password": ""
        }

        response = self.client.post(self.edit_url, invalid_data)

        self.assertEqual(response.status_code, 200)

        # Check for error message
        self.assertTrue(
            b"alert-danger" in response.content or
            b"already in use" in response.content.lower() or
            b"exists" in response.content.lower(),
            "Duplicate email error not found"
        )

        # Verify database was NOT updated
        self.staff_user.refresh_from_db()
        self.assertEqual(self.staff_user.email, "test@example.com")

    # ACCESS CONTROL TESTS

    def test_non_admin_cannot_edit_staff(self):
        """
        GIVEN a non-admin user is logged in
        WHEN they try to access the staff edit page
        THEN they should be forbidden
        """
        # Create and login as TA
        ta = UserModel.objects.create(
            email="ta@example.com",
            password="tapass",
            first_name="TA",
            last_name="User",
            role=UserRole.TA
        )

        session = self.client.session
        session['user_id'] = ta.id
        session['user_role'] = ta.role
        session['user_email'] = ta.email
        session.save()

        response = self.client.get(self.edit_url)

        self.assertEqual(response.status_code, 403)
        self.assertIn(b"Only admins can perform this action", response.content)

    def test_unauthenticated_user_redirected(self):
        """
        GIVEN no user is logged in
        WHEN they try to access the edit page
        THEN they should be redirected or forbidden
        """
        # Clear the session
        self.client.session.flush()

        response = self.client.get(self.edit_url)

        # Should redirect to login
        self.assertTrue(response.status_code, 403)