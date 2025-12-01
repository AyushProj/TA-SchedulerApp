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


    # tests for constructor
    def test_valid_constructor_creates_course(self):
        c = Course(20202, "CS361", "001", 66)

        # Should create course successfully
        self.assertIsNone(c.error)
        self.assertIsNotNone(c.model)

        self.assertEqual(c.model.code, 20202)
        self.assertEqual(c.model.name, "CS361")
        self.assertEqual(c.model.section, "001")
        self.assertEqual(c.model.instructorId, 66)

    def test_constructor_invalid_course_code_type(self):
        c = Course("abc", "CS361", "001", 55)
        self.assertEqual(c.error, "course_code must be an integer.")
        self.assertIsNone(c.model)

    def test_constructor_invalid_instructor_id_type(self):
        c = Course(10101, "CS361", "001", "not-int")
        self.assertEqual(c.error, "instructor_id must be an integer.")
        self.assertIsNone(c.model)

    def test_constructor_invalid_course_name_type(self):
        c = Course(10101, 123, "001", 55)
        self.assertEqual(c.error, "course_name must be a string.")
        self.assertIsNone(c.model)

    def test_constructor_invalid_course_section_type(self):
        c = Course(10101, "CS361", 123, 55)
        self.assertEqual(c.error, "course_section must be a string.")
        self.assertIsNone(c.model)

    def test_constructor_empty_course_name(self):
        c = Course(10101, "   ", "001", 55)
        self.assertEqual(c.error, "course_name cannot be empty.")
        self.assertIsNone(c.model)

    def test_constructor_empty_course_section(self):
        c = Course(10101, "CS361", "    ", 55)
        self.assertEqual(c.error, "course_section cannot be empty.")
        self.assertIsNone(c.model)

    def test_constructor_course_name_too_long(self):
        long_name = "X" * 300  # your model max is 255
        c = Course(10101, long_name, "001", 55)
        self.assertIn("course_name cannot be longer", c.error)
        self.assertIsNone(c.model)

    def test_constructor_course_section_too_long(self):
        long_section = "X" * 50  # max is 10
        c = Course(10101, "CS361", long_section, 55)
        self.assertIn("course_section cannot be longer", c.error)
        self.assertIsNone(c.model)

    def test_constructor_duplicate_course_code(self):
        # First creation succeeds
        Course(10101, "CS361", "001", 55)

        # Duplicate creation
        c2 = Course(10101, "CS362", "002", 88)

        self.assertEqual(c2.error, "A course with code 10101 already exists.")
        self.assertIsNone(c2.model)