from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

class TestAdminDeleteStaffAcc(TestCase):
    def setUp(self):
        # Create admin who performs the deletion
        self.admin = User.objects.create_user(
            email="admin@uwm.edu",
            password="abc",
            is_staff=True,
            is_superuser=True,
        )

        # staff user
        self.staff_user = User.objects.create_user(
            email="staff@uwm.edu",
            password="123",
            is_staff=True,
            is_superuser=False,
        )

        # Another admin account (restricted from deletion)
        self.other_admin = User.objects.create_user(
            email="otheradmin@example.com",
            password="password123",
            is_staff=True,
            is_superuser=True,
        )
        self.client.login(email="admin@uwm.edu", password="abc")

    # ACCEPTANCE CRITERIA 1

    def test_1a(self):
        url = reverse("account_delete", args=[self.staff_user.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Are you sure you want to delete")
        self.assertContains(response, "staff@uwm.edu")

    def test_1b(self):
        url = reverse("account_delete", args=[self.staff_user.id])
        response = self.client.get(url)

        # Still exists because GET is only the confirmation page
        self.assertTrue(
            User.objects.filter(email="staff@uwm.edu").exists()
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirm deletion")

    # ACCEPTANCE CRITERIA 2

    def test_2a(self):
        url = reverse("account_delete", args=[self.other_admin.id])
        response = self.client.get(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You do not have permission")

        # Ensure admin was NOT deleted
        self.assertTrue(
            User.objects.filter(email="otheradmin@example.com").exists()
        )

    def test_2b(self):
        url = reverse("account_delete", args=[self.other_admin.id])
        response = self.client.get(url)

        # Example: You may redirect to a login page or re-auth page
        # Adjust this depending on your implementation
        self.assertIn(response.status_code, [302, 303])

        # Make sure the redirect is not the deletion page
        self.assertNotEqual(response.url, url)

        # The admin account must still exist
        self.assertTrue(
            User.objects.filter(email="otheradmin@example.com").exists()
        )
