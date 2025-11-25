from django.test import TestCase
from SchedulerApp.models import UserModel, UserRole


class AdminEditStaffAcceptanceTests(TestCase):

    def setUp(self):
        # Staff account (TA)
        self.staff = UserModel.objects.create(
            email="staff@example.com",
            password="staff123",
            first_name="Staff",
            last_name="User",
            role=UserRole.TA
        )

        # Admin account
        self.admin = UserModel.objects.create(
            email="admin@example.com",
            password="adminpass123",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )

        # Direct URL paths
        self.accounts_page_url = "/admin/staff/"
        self.account_edit_url = f"/admin/staff/{self.staff.id}/edit/"

    def test_non_admin_cannot_edit_accounts(self):
        """
        GIVEN a user is not logged in as an Administrator
        WHEN they try to access the account editing page
        THEN they are blocked (403 OR redirected)
        """
        self.client.login(email="staff@example.com", password="staff123")

        response = self.client.get(self.account_edit_url)

        # At this stage, any of these is acceptable:
        # 403 Forbidden
        # redirect to login
        # redirect to "no permission" page
        # So test for "not allowed":
        self.assertIn(response.status_code, [302, 403])

    def test_non_admin_cannot_edit_accounts_post(self):
        """
        GIVEN a user is not logged in as an Administrator
        WHEN they try to submit changes to an account
        THEN they are blocked (403 OR redirected) and DB is unchanged
        """
        self.client.login(email="staff@example.com", password="staff123")
        invalid_data = {"email": "hacked@example.com"}
        response = self.client.post(self.account_edit_url, invalid_data)
        self.assertIn(response.status_code, [302, 403])
        self.staff.refresh_from_db()
        self.assertEqual(self.staff.email, "staff@example.com")

    def test_admin_cannot_update_account_with_invalid_data(self):
        """
        GIVEN a user is logged in as an Administrator
        WHEN they submit invalid edits to a staff account
        THEN the update fails and the user is notified
        (template not required — only db check needed)
        """
        self.client.login(email="admin@example.com", password="adminpass123")

        invalid_data = {
            "email": "",  # invalid
        }

        response = self.client.post(self.account_edit_url, invalid_data)

        # Should return to the same page with form errors (200 OK)
        self.assertEqual(response.status_code, 200)

        # Database should remain unchanged
        self.staff.refresh_from_db()

        # Email should not update since it was blank
        self.assertEqual(self.staff.email, "staff@example.com")

    def test_admin_can_update_account_with_valid_data(self):
        """
        GIVEN a user is logged in as an Administrator
        WHEN they submit valid edits to a staff account
        THEN the update succeeds and database reflects the changes
        """
        self.client.login(email="admin@example.com", password="adminpass123")
        valid_data = {
            "email": "newstaff@example.com",
            "first_name": "Updated",
            "last_name": "Staff"
        }
        response = self.client.post(self.account_edit_url, valid_data)
        # Successful update usually redirects
        self.assertEqual(response.status_code, 302)
        self.staff.refresh_from_db()
        self.assertEqual(self.staff.email, "newstaff@example.com")
        self.assertEqual(self.staff.first_name, "Updated")
        self.assertEqual(self.staff.last_name, "Staff")