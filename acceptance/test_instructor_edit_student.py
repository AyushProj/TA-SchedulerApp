from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client
from SchedulerApp.models import UserModel, UserRole, CourseModel


class InstructorAcceptanceTests(TestCase):

    def setUp(self):
        self.client = Client()

        # Create instructor
        self.instructor = UserModel.objects.create(
            email="instructor@uwm.edu",
            password="instructorpass",
            first_name="Instructor",
            last_name="User",
            role=UserRole.INSTRUCTOR
        )

        # Create course
        self.course = CourseModel.objects.create(
            code=101,
            name="CS361",
            section="001",
            instructorId=self.instructor.id
        )

        # Other users
        self.admin = UserModel.objects.create(
            email="admin@uwm.edu",
            password="adminpass",
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )

        self.ta = UserModel.objects.create(
            email="ta@uwm.edu",
            password="tapass",
            first_name="TA",
            last_name="User",
            role=UserRole.TA
        )

        # Student
        self.student = UserModel.objects.create(
            email="student1@uwm.edu",
            first_name="NotChange",
            last_name="NotChange",
            role=UserRole.STUDENT,
            password="studentpass"
        )

        # URLs
        self.edit_url = f"/instructor/courses/{self.course.code}/students/{self.student.id}/edit/"
        self.upload_url = f"/instructor/courses/{self.course.code}/students/upload/"

    # ---------------------------
    # EDIT STUDENT PASSWORD TESTS
    # ---------------------------

    def test_non_instructor_cannot_edit_student(self):
        session = self.client.session
        session['user_id'] = self.ta.id
        session['user_role'] = self.ta.role
        session['user_email'] = self.ta.email
        session.save()

        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 403)

    def test_instructor_can_edit_password(self):
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        new_password = "newpassword123"
        response = self.client.post(self.edit_url, data={"password": new_password})
        self.assertEqual(response.status_code, 200)

        self.student.refresh_from_db()
        self.assertEqual(self.student.password, new_password)

    def test_instructor_cannot_submit_empty_password(self):
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={"password": ""})
        self.assertEqual(response.status_code, 200)

        self.student.refresh_from_db()
        self.assertEqual(self.student.password, "studentpass")

    def test_admin_cannot_edit_student_via_instructor_url(self):
        session = self.client.session
        session['user_id'] = self.admin.id
        session['user_role'] = self.admin.role
        session['user_email'] = self.admin.email
        session.save()

        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 403)

    def test_instructor_can_view_edit_form(self):
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.student.email.encode())
        self.assertContains(response, self.student.first_name.encode())
        self.assertContains(response, self.student.last_name.encode())

    # ---------------------------
    # UPLOAD STUDENT TESTS
    # ---------------------------

    def test_non_instructor_cannot_upload(self):
        session = self.client.session
        session['user_id'] = self.ta.id
        session['user_role'] = self.ta.role
        session['user_email'] = self.ta.email
        session.save()

        response = self.client.get(self.upload_url)
        self.assertEqual(response.status_code, 403)

    def test_instructor_can_upload_students_txt_file(self):
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        txt_content = b"newstudent1@uwm.edu\nnewstudent2@uwm.edu"
        uploaded_file = SimpleUploadedFile("students.txt", txt_content, content_type="text/plain")

        self.client.post(self.upload_url, data={"student_file": uploaded_file})

        # Database checks only
        self.assertTrue(UserModel.objects.filter(email="newstudent1@uwm.edu").exists())
        self.assertTrue(UserModel.objects.filter(email="newstudent2@uwm.edu").exists())

    def test_upload_skips_existing_emails(self):
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        txt_content = f"{self.student.email}\nnewstudent3@uwm.edu".encode()
        uploaded_file = SimpleUploadedFile("students.txt", txt_content, content_type="text/plain")

        self.client.post(self.upload_url, data={"student_file": uploaded_file})

        # Check that existing student was not duplicated
        self.assertEqual(UserModel.objects.filter(email=self.student.email).count(), 1)

        # Check new student created
        self.assertTrue(UserModel.objects.filter(email="newstudent3@uwm.edu").exists())
