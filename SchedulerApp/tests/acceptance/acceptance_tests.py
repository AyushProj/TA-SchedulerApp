from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class AdminEditStaffAcceptanceTests(TestCase):

    def setUp(self):
        # Staff account to be edited
        self.staff = User.objects.create_user(
            email="staff@example.com",
            password="staff123",
            is_staff=True,
            is_superuser=False,
        )

        # Admin account
        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="adminpass123",
            is_staff=True,
            is_superuser=True,
        )

        # Example URL names
        self.accounts_page_url = reverse("accounts_list")
        self.account_edit_url = reverse("account_edit", args=[self.staff.id])

    # ────────────────────────────────────────────────
    # GIVEN user is NOT an admin
    # WHEN they visit the accounts page
    # THEN edit/create/delete options do not exist
    # In backend terms: they should not be allowed to edit accounts.
    # ────────────────────────────────────────────────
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

    # ────────────────────────────────────────────────
    # GIVEN user IS an admin
    # WHEN they try to update account with INVALID data
    # THEN the update does NOT go through
    # AND user is given feedback (status 200, same page)
    # ────────────────────────────────────────────────
    def test_admin_cannot_update_account_with_invalid_data(self):
        """
        GIVEN a user is logged in as an Administrator
        WHEN they submit invalid edits to a staff account
        THEN the update fails and the user is notified
        (template not required — only db check needed)
        """

        self.client.login(email="admin@example.com", password="adminpass123")

        invalid_data = {
            "email": "",   # invalid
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
        valid_data = {"email": "newstaff@example.com"}
        response = self.client.post(self.account_edit_url, valid_data)
        # Successful update usually redirects
        self.assertEqual(response.status_code, 302)
        self.staff.refresh_from_db()
        self.assertEqual(self.staff.email, "newstaff@example.com")