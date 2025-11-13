from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
# from SchedulerApp.models import Course   # ← when you create it

User = get_user_model()


class AdminCreateCourseAcceptanceTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="password123",
            is_staff=True,# or different  "is_admin" flag
            is_superuser=True,# will adjust after we write auth model
        )
        self.client.login(email="admin@example.com", password="password123")
        #self.assertEqual(response.status_code, 302) I dont check for it here since this test is just for course create
    def test_admin_can_create_course_with_valid_data(self):

        #GIVEN logged-in admin
        #WHEN they go to course creation page and submit valid data
        #THEN course is created and appears in course list

        url = reverse("course_create")
        data = {
            "name": "CS101",
            "code": "CS101",
            "description": "Intro course to Computer Science major",
        }

        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        # self.assertTrue(Course.objects.filter(code="CS101").exists()) #add these lines later when we create classes
        # self.assertContains(response, "CS101")  # course appears in list

    def test_admin_cannot_create_course_with_invalid_data(self):

        #GIVEN a logged-in admin
        #WHEN they submit empty/invalid fields
        #THEN nothing is added and they see feedback



        url = reverse("course_create")
        data = {
            "name": "",#AKA invalid input
            "code": "",
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 200)
        # self.assertFalse(Course.objects.exists()) #add these lines later when we create classes
        # self.assertContains(response, "This field is required", status_code=200)
