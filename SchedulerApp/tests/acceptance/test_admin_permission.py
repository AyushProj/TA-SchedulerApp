from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

#using group as roles
User = get_user_model()

class EditStaffAccountAcceptanceTest(TestCase):
    def setUp(self):
        self.client = Client()

        #using built in group as roles to make life easier
        self.admin_group = Group.objects.create(name="admin")
        self.ta_group = Group.objects.create(name="TA")

        # Create an admin user
        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="adminpass"
        )
        self.admin.groups.add(self.admin_group)

        # Create a TA user
        self.ta = User.objects.create_user(
            email="ta@example.com",
            password="tapass"
        )
        self.ta.groups.add(self.ta_group)

        # TA to be used in edit
        self.target_ta = User.objects.create_user(
            email="ta2@example.com",
            password="tapass2"
        )
        self.target_ta.groups.add(self.ta_group)

    def test_non_admin_cant_edit(self):

        #GIVEN a user is not logged in as an Administrator
        #WHEN they go to the account page
        #THEN they should not see or access edit options

        self.client.login(email="ta@example.com", password="tapass") #logs in as TA
        response = self.client.get("/scheduler/admin/user/")
        #SHOUlD return 404 as it's a TA not an admin
        self.assertEqual(response.status_code, 404)

        edit_url = f"/scheduler/admin/user/{self.target_ta.id}/edit/"
        edit_response = self.client.get(edit_url)

        #making sure that status code give error
        self.assertEqual(response.status_code, 404)

    def test_admin_cant_update_with_invalid_data(self):

        #GIVEN a user is logged in as an Administrator
        #WHEN they try to update a staff account with invalid data
        #THEN the update should fail and show an error message

        self.client.login(email="admin@example.com", password="adminpass")

        edit_url = f"/scheduler/admin/user/{self.target_ta.id}/edit/"
        invalid_data = {
            "email": "wrongEmail",
            "first_name": "firstName",
            "last_name": "lastName"
        }


        response = self.client.post(edit_url, invalid_data)
        #checking
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "error", msg_prefix="Should show error message for invalid data")

        self.target_ta.refresh_from_db()
        self.assertEqual(self.target_ta.email, "ta2@example.com")

    def test_admin_can_update_with_valid_data(self):
        # GIVEN a user is logged in as an Administrator
        # WHEN the admin submits valid updated data
        # THEN the update should succeed

        self.client.login(email="admin@example.com", password="adminpass")

        edit_url = f"/scheduler/admin/user/{self.target_ta.id}/edit/"

        valid_data = {
            "email": "updated_ta@example.com",
            "first_name": "firstName",
            "last_name": "lastName"
        }

        response = self.client.post(edit_url, valid_data, follow=True)

        #check if it redirects
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.redirect_chain, "Should redirect after successful update for valid data")

        self.target_ta.refresh_from_db()

        # Check
        self.assertEqual(self.target_ta.email, "updated_ta@example.com")
        self.assertEqual(self.target_ta.first_name, "firstName")
        self.assertEqual(self.target_ta.last_name, "lastName")
