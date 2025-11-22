import unittest
from classes.User import User

class TestUser(unittest.TestCase):

    def setUp(self):
        self.user = User(email="test@example.com", first_name="Test", last_name="User")

    def test_user_creation(self):
        # Test the initialization of User object
        self.assertEqual(self.user.email, "test@example.com")
        self.assertEqual(self.user.first_name, "Test")
        self.assertEqual(self.user.last_name, "User")

    def test_login(self):
        # Assuming login returns True for correct credentials or is stubbed
        result = self.user.login(email="test@example.com", password="password123")
        self.assertIsNotNone(result)  # Adjust based on actual behavior

    def test_logout(self):
        # Assuming logout returns True when successful or is stubbed
        result = self.user.logout()
        self.assertIsNotNone(result)  # Adjust based on actual behavior

    def test_get_name(self):
        # Pretend get_name returns a string with full name
        name = self.user.get_name(user_id=1)
        self.assertIsInstance(name, str)

    def test_get_role(self):
        # Pretend get_role returns a string like 'student', 'admin', etc.
        role = self.user.get_role(user_id=1)
        self.assertIsInstance(role, str)

if __name__ == "__main__":
    unittest.main()
