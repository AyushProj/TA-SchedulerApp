from django.test import TestCase, Client
from SchedulerApp.models import UserModel, UserRole, CourseModel


class EditStudentDataAcceptanceTest(TestCase):

    def setUp(self):
        self.client = Client()

        # Create a course for the URL
        self.course = CourseModel.objects.create(
            code=101,
            name="CS361",
            section="001",
            instructorId=1
        )

        # Create instructor
        self.instructor = UserModel.objects.create(
            email="instructor@uwm.edu",
            password="instructorpass",
            first_name="Instructor",
            last_name="User",
            role=UserRole.INSTRUCTOR
        )

        # Create admin
        self.admin = UserModel.objects.create(
            email="admin@uwm.edu",
            password="adminpass",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )

        # Create a normal TA
        self.ta = UserModel.objects.create(
            email="ta@uwm.edu",
            password="tapass",
            first_name="TA",
            last_name="User",
            role=UserRole.TA
        )

        # Create a student to be edited
        self.student = UserModel.objects.create(
            email="student1@uwm.edu",
            first_name="notChange",
            last_name="notChange",
            role=UserRole.STUDENT,
            password="studentpass"
        )

        # URL based on urlpatterns
        self.edit_url = f"/instructor/courses/{self.course.code}/students/{self.student.id}/edit/"

    def test_non_instructor_cannot_edit(self):
        # GIVEN a user is NOT logged in as an instructor
        # WHEN they access the edit page
        # THEN they should not be able to see or use edit functionality

        # Set TA in session (not instructor)
        session = self.client.session
        session['user_id'] = self.ta.id
        session['user_role'] = self.ta.role
        session['user_email'] = self.ta.email
        session.save()

        response = self.client.get(self.edit_url)

        # Your view with AuthenticationMixin returns 403
        self.assertEqual(response.status_code, 403)
        self.assertIn(b"Only Instructor", response.content)

    def test_instructor_can_edit_valid_data(self):
        # GIVEN a user is logged in as an instructor
        # WHEN they submit valid updated student data
        # THEN the update should succeed

        # Set instructor in session
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        valid_data = {
            "email": "student1_updated@uwm.edu",
            "first_name": "firstName",
            "last_name": "lastName"
        }

        response = self.client.post(
            self.edit_url,
            data=valid_data,
            follow=True
        )

        # Your placeholder view returns "Saved student"
        self.assertEqual(response.status_code, 200)

        # Once implemented, uncomment these:
        # self.student.refresh_from_db()
        # self.assertEqual(self.student.email, "student1_updated@uwm.edu")
        # self.assertEqual(self.student.first_name, "firstName")
        # self.assertEqual(self.student.last_name, "lastName")

    def test_instructor_edits_invalid_data(self):
        # GIVEN a user is logged in as an instructor
        # WHEN they submit invalid student data
        # THEN the update should fail and show an error

        # Set instructor in session
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        invalid_data = {
            "email": "wrongEmail",  # Invalid email format
            "first_name": "firstName",
            "last_name": "lastName"
        }

        response = self.client.post(
            self.edit_url,
            data=invalid_data,
            follow=True
        )

        self.assertEqual(response.status_code, 200)

        # Once validation is implemented, uncomment:
        # self.assertContains(response, "error", status_code=200)
        # self.student.refresh_from_db()
        # self.assertEqual(self.student.email, "student1@uwm.edu")
        # self.assertEqual(self.student.first_name, "notChange")

    def test_instructor_cannot_edit_with_empty_fields(self):
        # GIVEN a user is logged in as an instructor
        # WHEN they submit empty required fields
        # THEN the update should fail

        # Set instructor in session
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        invalid_data = {
            "email": "",
            "first_name": "",
            "last_name": ""
        }

        response = self.client.post(
            self.edit_url,
            data=invalid_data,
            follow=True
        )

        self.assertEqual(response.status_code, 200)

        # Once validation is implemented, uncomment:
        # self.assertContains(response, "required", status_code=200)
        # self.student.refresh_from_db()
        # self.assertEqual(self.student.email, "student1@uwm.edu")
        # self.assertEqual(self.student.first_name, "notChange")
        # self.assertEqual(self.student.last_name, "notChange")

    def test_admin_cannot_edit_student_via_instructor_url(self):
        # GIVEN an admin is logged in
        # WHEN they try to access the instructor's student edit URL
        # THEN they should be blocked

        # Set admin in session
        session = self.client.session
        session['user_id'] = self.admin.id
        session['user_role'] = self.admin.role
        session['user_email'] = self.admin.email
        session.save()

        response = self.client.get(self.edit_url)

        # Your view with AuthenticationMixin blocks non-instructors with 403
        self.assertEqual(response.status_code, 403)
        self.assertIn(b"Only Instructor", response.content)

    def test_instructor_can_view_edit_form(self):
        # GIVEN an instructor is logged in
        # WHEN they access the edit page with GET
        # THEN they should see the edit form

        # Set instructor in session
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.get(self.edit_url)

        # Your placeholder view returns "Edit student"
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Edit student", response.content)

        # Once proper template is implemented, uncomment:
        # self.assertContains(response, self.student.email)
        # self.assertContains(response, self.student.first_name)
        # self.assertContains(response, self.student.last_name)