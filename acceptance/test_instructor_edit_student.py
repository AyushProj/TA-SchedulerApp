from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client
from SchedulerApp.models import UserModel, UserRole, CourseModel, StudentEnrollmentModel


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

        # Enroll student in course
        StudentEnrollmentModel.objects.create(
            student=self.student,
            course=self.course
        )

        # URLs
        self.edit_url = f"/instructor/courses/{self.course.code}/students/{self.student.id}/edit/"
        self.upload_url = f"/instructor/courses/{self.course.code}/students/upload/"

    # ---------------------------
    # EDIT STUDENT - POSITIVE TESTS
    # ---------------------------

    def test_instructor_can_view_edit_form(self):
        """
        GIVEN an instructor is logged in
        WHEN they access the edit student page
        THEN they should see the form with current student data
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.student.email.encode(), response.content)
        self.assertIn(self.student.first_name.encode(), response.content)
        self.assertIn(self.student.last_name.encode(), response.content)

    def test_instructor_can_edit_password(self):
        """
        GIVEN an instructor is logged in
        WHEN they change a student's password
        THEN the password should be updated
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        new_password = "newpassword123"
        response = self.client.post(self.edit_url, data={
            "email": self.student.email,
            "first_name": self.student.first_name,
            "last_name": self.student.last_name,
            "password": new_password
        })

        self.assertEqual(response.status_code, 200)

        self.student.refresh_from_db()
        self.assertEqual(self.student.password, new_password)

    def test_instructor_can_edit_name(self):
        """
        GIVEN an instructor is logged in
        WHEN they change a student's name
        THEN the name should be updated
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={
            "email": self.student.email,
            "first_name": "NewFirst",
            "last_name": "NewLast",
            "password": ""  # Leave password blank
        })

        self.assertEqual(response.status_code, 200)

        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "NewFirst")
        self.assertEqual(self.student.last_name, "NewLast")
        self.assertEqual(self.student.password, "studentpass")  # Password unchanged

    def test_instructor_can_edit_email(self):
        """
        GIVEN an instructor is logged in
        WHEN they change a student's email
        THEN the email should be updated
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={
            "email": "newemail@uwm.edu",
            "first_name": self.student.first_name,
            "last_name": self.student.last_name,
            "password": ""
        })

        self.assertEqual(response.status_code, 200)

        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "newemail@uwm.edu")

    def test_instructor_can_edit_all_fields(self):
        """
        GIVEN an instructor is logged in
        WHEN they update all student fields at once
        THEN all fields should be updated
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={
            "email": "complete@uwm.edu",
            "first_name": "Complete",
            "last_name": "Update",
            "password": "newpass123"
        })

        self.assertEqual(response.status_code, 200)

        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "complete@uwm.edu")
        self.assertEqual(self.student.first_name, "Complete")
        self.assertEqual(self.student.last_name, "Update")
        self.assertEqual(self.student.password, "newpass123")

    def test_instructor_can_edit_without_changing_password(self):
        """
        GIVEN an instructor is logged in
        WHEN they update student info but leave password blank
        THEN other fields update but password remains unchanged
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        original_password = self.student.password

        response = self.client.post(self.edit_url, data={
            "email": "updated@uwm.edu",
            "first_name": "Updated",
            "last_name": "Name",
            "password": ""  # Empty password
        })

        self.assertEqual(response.status_code, 200)

        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "updated@uwm.edu")
        self.assertEqual(self.student.first_name, "Updated")
        self.assertEqual(self.student.last_name, "Name")
        self.assertEqual(self.student.password, original_password)

    # ---------------------------
    # EDIT STUDENT - NEGATIVE TESTS
    # ---------------------------

    def test_instructor_cannot_submit_empty_email(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit with empty email
        THEN the update should fail with error
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={
            "email": "",
            "first_name": "Test",
            "last_name": "User",
            "password": ""
        })

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b"alert-danger" in response.content or
            b"required" in response.content.lower()
        )

        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student1@uwm.edu")

    def test_instructor_cannot_submit_empty_first_name(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit with empty first name
        THEN the update should fail with error
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={
            "email": self.student.email,
            "first_name": "",
            "last_name": "User",
            "password": ""
        })

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b"alert-danger" in response.content or
            b"required" in response.content.lower()
        )

        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "NotChange")

    def test_instructor_cannot_submit_empty_last_name(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit with empty last name
        THEN the update should fail with error
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={
            "email": self.student.email,
            "first_name": "Test",
            "last_name": "",
            "password": ""
        })

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b"alert-danger" in response.content or
            b"required" in response.content.lower()
        )

        self.student.refresh_from_db()
        self.assertEqual(self.student.last_name, "NotChange")

    def test_instructor_cannot_use_invalid_email(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit an invalid email format
        THEN the update should fail with error
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={
            "email": "not-an-email",
            "first_name": "Test",
            "last_name": "User",
            "password": ""
        })

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b"alert-danger" in response.content or
            b"invalid email" in response.content.lower()
        )

        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student1@uwm.edu")

    def test_instructor_cannot_use_duplicate_email(self):
        """
        GIVEN an instructor is logged in and another student exists
        WHEN they try to change email to an existing email
        THEN the update should fail with error
        """
        # Create another student
        other_student = UserModel.objects.create(
            email="other@uwm.edu",
            first_name="Other",
            last_name="Student",
            role=UserRole.STUDENT,
            password="pass"
        )

        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.edit_url, data={
            "email": "other@uwm.edu",  # Try to use existing email
            "first_name": "Test",
            "last_name": "User",
            "password": ""
        })

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b"alert-danger" in response.content or
            b"already in use" in response.content.lower()
        )

        self.student.refresh_from_db()
        self.assertEqual(self.student.email, "student1@uwm.edu")

    # ---------------------------
    # EDIT STUDENT - ACCESS CONTROL TESTS
    # ---------------------------

    def test_non_instructor_cannot_edit_student(self):
        """
        GIVEN a TA is logged in
        WHEN they try to edit a student
        THEN they should be forbidden
        """
        session = self.client.session
        session['user_id'] = self.ta.id
        session['user_role'] = self.ta.role
        session['user_email'] = self.ta.email
        session.save()

        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 403)

    def test_admin_cannot_edit_student_via_instructor_url(self):
        """
        GIVEN an admin is logged in
        WHEN they try to access instructor's edit student page
        THEN they should be forbidden
        """
        session = self.client.session
        session['user_id'] = self.admin.id
        session['user_role'] = self.admin.role
        session['user_email'] = self.admin.email
        session.save()

        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 403)

    def test_wrong_instructor_cannot_edit_student(self):
        """
        GIVEN a different instructor is logged in
        WHEN they try to edit a student from another instructor's course
        THEN they should be forbidden
        """
        # Create another instructor
        other_instructor = UserModel.objects.create(
            email="other_instructor@uwm.edu",
            password="pass",
            first_name="Other",
            last_name="Instructor",
            role=UserRole.INSTRUCTOR
        )

        session = self.client.session
        session['user_id'] = other_instructor.id
        session['user_role'] = other_instructor.role
        session['user_email'] = other_instructor.email
        session.save()

        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 403)

    # ---------------------------
    # UPLOAD STUDENT - POSITIVE TESTS
    # ---------------------------

    def test_instructor_can_upload_students_txt_file(self):
        """
        GIVEN an instructor is logged in
        WHEN they upload a valid .txt file with student emails
        THEN students should be created
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        txt_content = b"newstudent1@uwm.edu\nnewstudent2@uwm.edu"
        uploaded_file = SimpleUploadedFile("students.txt", txt_content, content_type="text/plain")

        response = self.client.post(self.upload_url, data={"student_file": uploaded_file})

        self.assertEqual(response.status_code, 200)

        # Database checks
        self.assertTrue(UserModel.objects.filter(email="newstudent1@uwm.edu").exists())
        self.assertTrue(UserModel.objects.filter(email="newstudent2@uwm.edu").exists())

    def test_upload_skips_existing_emails(self):
        """
        GIVEN an instructor is logged in
        WHEN they upload a file containing existing student emails
        THEN existing students should be skipped, new ones created
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        txt_content = f"{self.student.email}\nnewstudent3@uwm.edu".encode()
        uploaded_file = SimpleUploadedFile("students.txt", txt_content, content_type="text/plain")

        response = self.client.post(self.upload_url, data={"student_file": uploaded_file})

        self.assertEqual(response.status_code, 200)

        # Check that existing student was not duplicated
        self.assertEqual(UserModel.objects.filter(email=self.student.email).count(), 1)

        # Check new student created
        self.assertTrue(UserModel.objects.filter(email="newstudent3@uwm.edu").exists())

    # ---------------------------
    # UPLOAD STUDENT - NEGATIVE TESTS
    # ---------------------------

    def test_non_instructor_cannot_upload(self):
        """
        GIVEN a TA is logged in
        WHEN they try to access the upload page
        THEN they should be forbidden
        """
        session = self.client.session
        session['user_id'] = self.ta.id
        session['user_role'] = self.ta.role
        session['user_email'] = self.ta.email
        session.save()

        response = self.client.get(self.upload_url)
        self.assertEqual(response.status_code, 403)

    def test_instructor_cannot_upload_without_file(self):
        """
        GIVEN an instructor is logged in
        WHEN they submit without selecting a file
        THEN they should see an error
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        response = self.client.post(self.upload_url, data={})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b"No file uploaded" in response.content or
            b"error" in response.content.lower()
        )

    def test_instructor_cannot_upload_non_txt_file(self):
        """
        GIVEN an instructor is logged in
        WHEN they upload a non-.txt file
        THEN they should see an error
        """
        session = self.client.session
        session['user_id'] = self.instructor.id
        session['user_role'] = self.instructor.role
        session['user_email'] = self.instructor.email
        session.save()

        csv_content = b"email\nstudent@uwm.edu"
        uploaded_file = SimpleUploadedFile("students.csv", csv_content, content_type="text/csv")

        response = self.client.post(self.upload_url, data={"student_file": uploaded_file})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b".txt file" in response.content or
            b"error" in response.content.lower()
        )