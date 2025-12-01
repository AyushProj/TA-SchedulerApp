from django.test import TestCase
from SchedulerApp.models import UserModel, UserRole


class TestAdminDeleteStaffAcc(TestCase):
    def setUp(self):
        # Create admin who performs the deletion
        self.admin = UserModel.objects.create(
            email="admin@uwm.edu",
            password="abc",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )

        # Staff user (TA)
        self.staff_user = UserModel.objects.create(
            email="staff@uwm.edu",
            password="123",
            first_name="Staff",
            last_name="User",
            role=UserRole.TA
        )

        # Another admin account (restricted from deletion)
        self.other_admin = UserModel.objects.create(
            email="otheradmin@example.com",
            password="password123",
            first_name="Other",
            last_name="Admin",
            role=UserRole.ADMIN
        )
        self.client.login(email="admin@uwm.edu", password="abc")

    # ACCEPTANCE CRITERIA 1

    def test_1a(self):
        url = f"/admin/staff/{self.staff_user.id}/delete/"
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Are you sure you want to delete")
        self.assertContains(response, "staff@uwm.edu")

    def test_1b(self):
        url = f"/admin/staff/{self.staff_user.id}/delete/"
        response = self.client.get(url)

        # Still exists because GET is only the confirmation page
        self.assertTrue(
            UserModel.objects.filter(email="staff@uwm.edu").exists()
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirm deletion")

    # ACCEPTANCE CRITERIA 2

    def test_2a(self):
        url = f"/admin/staff/{self.other_admin.id}/delete/"
        response = self.client.get(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You do not have permission")

        # Ensure admin was NOT deleted
        self.assertTrue(
            UserModel.objects.filter(email="otheradmin@example.com").exists()
        )

    def test_2b(self):
        url = f"/admin/staff/{self.other_admin.id}/delete/"
        response = self.client.get(url)

        # Example: You may redirect to a login page or re-auth page
        # Adjust this depending on your implementation
        self.assertIn(response.status_code, [302, 303])

        # Make sure the redirect is not the deletion page
        self.assertNotEqual(response.url, url)

        # The admin account must still exist
        self.assertTrue(
            UserModel.objects.filter(email="otheradmin@example.com").exists()
        )

    def test_admin_can_delete_staff_account(self):
        # GIVEN a logged-in admin
        # WHEN they POST to delete a staff account
        # THEN the account should be deleted

        url = f"/admin/staff/{self.staff_user.id}/delete/"
        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)

        # Verify the staff account was deleted
        self.assertFalse(
            UserModel.objects.filter(email="staff@uwm.edu").exists()
        )

    def test_admin_cannot_delete_own_account(self):
        # GIVEN a logged-in admin
        # WHEN they try to delete their own account
        # THEN the deletion should be prevented

        url = f"/admin/staff/{self.admin.id}/delete/"
        response = self.client.get(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "cannot delete your own account")

        # Ensure admin account still exists
        self.assertTrue(
            UserModel.objects.filter(email="admin@uwm.edu").exists()
        )