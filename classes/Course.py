from SchedulerApp.models import CourseModel
from django.core.exceptions import ObjectDoesNotExist

class Course:

    @staticmethod
    def create_course(course_code, course_name, course_section, instructor_id):
        course = CourseModel.objects.create(
            code=course_code,
            name=course_name,
            section=course_section,
            instructorId=instructor_id
        )
        return course.code

    @staticmethod
    def delete_course(course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            course.delete()
            return True

        except ObjectDoesNotExist:
            return False

    @staticmethod
    def get_course_section(course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.section

        except ObjectDoesNotExist:
            raise KeyError("Course not found")

    @staticmethod
    def get_course_name(course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.name

        except ObjectDoesNotExist:
            raise KeyError("Course not found")

    @staticmethod
    def get_course_instructor_id(course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.instructorId

        except ObjectDoesNotExist:
            raise KeyError("Course not found")
