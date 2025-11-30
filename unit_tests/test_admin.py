from django.test import TestCase
from classes.Admin import Administrator


class TestAdministrator(TestCase):

    def setUp(self):
        # Create an admin object
        self.admin = Administrator(
            email="admin@uwm.edu",
            first_name="John",
            last_name="Doe"
        )

    #test for create_course
    def test_create_course_valid(self):
        response = self.admin.create_course(
            course_code=12345,
            course_name="CS361",
            section="001"
        )
        self.assertEqual(response["status"], "success")

    def test_create_course_invalid_code_not_integer(self):
        response = self.admin.create_course(
            course_code="12345",
            course_name="CS101",
            section="001"
        )
        self.assertEqual(response["status"], "error")

    def test_create_course_invalid_code_too_small(self):
        response = self.admin.create_course(
            course_code=9999,
            course_name="CS101",
            section="001"
        )
        self.assertEqual(response["status"], "error")

    def test_create_course_invalid_code_too_large(self):
        response = self.admin.create_course(
            course_code=100000,
            course_name="CS210",
            section="001"
        )
        self.assertEqual(response["status"], "error")

    def test_create_course_invalid_name_format(self):
        response = self.admin.create_course(
            course_code=54321,
            course_name="COMP101",
            section="001"
        )
        self.assertEqual(response["status"], "error")

    def test_create_course_missing_name(self):
        response = self.admin.create_course(
            course_code=12345,
            course_name="",
            section="001"
        )
        self.assertEqual(response["status"], "error")

    def test_create_course_invalid_section(self):
        response = self.admin.create_course(
            course_code=12345,
            course_name="CS101",
            section=None
        )
        self.assertEqual(response["status"], "error")


    # test for create_staff_account()
    def test_create_staff_account_valid(self):
        response = self.admin.create_staff_account(
            email="ta@uwm.edu",
            role="TA"
        )
        self.assertEqual(response["status"], "success")

    def test_create_staff_account_invalid_email(self):
        response = self.admin.create_staff_account(
            email="invalidEmail",
            role="TA"
        )
        self.assertEqual(response["status"], "error")

    def test_create_staff_account_missing_role(self):
        response = self.admin.create_staff_account(
            email="ta@uwm.edu",
            role=""
        )
        self.assertEqual(response["status"], "error")


    # test for delete_account()
    def test_delete_account_valid(self):
        response = self.admin.delete_account(user_id=1)
        self.assertEqual(response["status"], "success")

    def test_delete_account_invalid_id(self):
        response = self.admin.delete_account(user_id=None)
        self.assertEqual(response["status"], "error")

    def test_delete_account_negative_id(self):
        response = self.admin.delete_account(user_id=-10)
        self.assertEqual(response["status"], "error")


    # test for edit_account()
    def test_edit_account_valid(self):
        response = self.admin.edit_account(
            user_id=1,
            updated_data={"first_name": "Alice"}
        )
        self.assertEqual(response["status"], "success")

    def test_edit_account_missing_data(self):
        response = self.admin.edit_account(
            user_id=1,
            updated_data={}
        )
        self.assertEqual(response["status"], "error")

    def test_edit_account_invalid_id(self):
        response = self.admin.edit_account(
            user_id=None,
            updated_data={"first_name": "A"}
        )
        self.assertEqual(response["status"], "error")


    # test for assign_staff_to_section()
    def test_assign_staff_to_section_valid(self):
        response = self.admin.assign_staff_to_section(staff_id=2, course_section_id=10)
        self.assertEqual(response["status"], "success")

    def test_assign_staff_to_section_invalid_staff(self):
        response = self.admin.assign_staff_to_section(staff_id=None, course_section_id=10)
        self.assertEqual(response["status"], "error")

    def test_assign_staff_to_section_invalid_section(self):
        response = self.admin.assign_staff_to_section(staff_id=2, course_section_id=None)
        self.assertEqual(response["status"], "error")


    # test for view_course_schedule()
    def test_view_course_schedule_valid(self):
        response = self.admin.view_course_schedule(course_id=5)
        self.assertIsInstance(response, list)

    def test_view_course_schedule_invalid_id(self):
        response = self.admin.view_course_schedule(course_id=None)
        self.assertEqual(response, [])

    def test_view_course_schedule_negative_id(self):
        response = self.admin.view_course_schedule(course_id=-3)
        self.assertEqual(response, [])


    # test for view_staff_schedule()
    def test_view_staff_schedule_valid(self):
        response = self.admin.view_staff_schedule(staff_id=3)
        self.assertIsInstance(response, list)

    def test_view_staff_schedule_invalid(self):
        response = self.admin.view_staff_schedule(staff_id=None)
        self.assertEqual(response, [])

    def test_view_staff_schedule_negative_id(self):
        response = self.admin.view_staff_schedule(staff_id=-1)
        self.assertEqual(response, [])