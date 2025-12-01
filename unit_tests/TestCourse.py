from django.test import TestCase
from classes.Course import Course

class TestCourse(TestCase):

    def setUp(self):
        # Create Course object
        self.course = Course(course_code=10101,
            course_name="CS361",
            course_section="001",
            instructor_id=55)


    def test_get_course_name(self):
        name = self.course.get_course_name(course_code=10101)
        self.assertEqual(name, "CS361")

    def test_get_course_section(self):
        section = self.course.get_course_section(course_code=10101)
        self.assertEqual(section, "001")

    def test_get_course_instructor_id(self):
        instructor_id = self.course.get_course_instructor_id(course_code=10101)
        self.assertEqual(instructor_id, 55)

    def test_delete_course(self):
        result = self.course.delete_course(course_code=10101)
        self.assertTrue(result)
        with self.assertRaises(KeyError):
         self.course.get_course_name(course_code=10101)

    # To Do: Write tests for constructor