from django.test import TestCase
from SchedulerApp.models import UserModel, UserRole
from classes.User import User


class TestUser(TestCase):

    def setUp(self):
        # Create a real DB user

        # self.db_user = UserModel.objects.create(
        #     email="user@test.com",
        #     password="password123",
        #     first_name="John",
        #     last_name="Doe",
        #     role=UserRole.STUDENT
        # )

        # Create User wrapper
        self.user = User(email="user@test.com",
                         password="password123",
            first_name="John",
            last_name="Doe",
            role=UserRole.STUDENT) #

    def test_user_creation(self):
        self.assertEqual(self.user.email, "user@test.com")

    def test_login_correct_credentials(self):
        result = self.user.login(email="user@test.com", password="password123")
        self.assertTrue(result)

    def test_login_wrong_email(self):
        result = self.user.login(email="wrong@test.com", password="password123")
        self.assertFalse(result)

    def test_login_wrong_password(self):
        result = self.user.login(email="user@test.com", password="wrongpass")
        self.assertFalse(result)

    # def test_logout(self):
    #     result = self.user.logout()
    #     self.assertTrue(result)

    def test_get_first_name_valid(self):
        name = self.user.get_first_name(email="user@test.com")
        self.assertEqual(name, "John")

    def test_get_last_name_valid(self):
        name = self.user.get_last_name(email="user@test.com")
        self.assertEqual(name, "Doe")


    def test_get_first_name_invalid(self):
        name = self.user.get_first_name(email="invalid@test.com")
        self.assertFalse(name)

    def test_get_last_name_invalid(self):
        name = self.user.get_first_name(email="invalid@test.com")
        self.assertFalse(name)

    def test_get_role_valid(self):
        role = self.user.get_role(email="user@test.com")
        self.assertEqual(role, UserRole.STUDENT)

    def test_get_role_invalid(self):
        role = self.user.get_role(email="invalid@test.com")
        self.assertIsNone(role) # fallback
