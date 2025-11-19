import unittest
from classes.Course import Course

class TestCourse(unittest.TestCase):

    def setUp(self):
        # Create Course object
        self.course = Course()

        # Pretend create_course returns a course_id
        self.course_id = self.course.create_course(
            course_code=10101,
            course_name="Intro to Programming",
            section="001",
            instructor_id=55
        )

    def test_create_course(self):
        # Should return an integer course ID
        self.assertIsInstance(self.course_id, int)

    def test_get_course_name(self):
        name = self.course.get_course_name(self.course_id)
        self.assertEqual(name, "Intro to Programming")

    def test_get_course_section(self):
        section = self.course.get_course_section(self.course_id)
        self.assertEqual(section, "001")

    def test_get_course_instructor_id(self):
        instructor_id = self.course.get_course_instructor_id(self.course_id)
        self.assertEqual(instructor_id, 55)

    def test_delete_course(self):
        result = self.course.delete_course(self.course_id)
        self.assertTrue(result)
        with self.assertRaises(KeyError):
         self.course.get_course_name(self.course_id)

if __name__ == "__main__":
    unittest.main()
