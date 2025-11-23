from SchedulerApp.models import CourseModel
from django.core.exceptions import ObjectDoesNotExist

class Course:

    def create_course(self, course_code, course_name, course_section, instructor_id):
        course = CourseModel.objects.create(
            code=course_code,
            name=course_name,
            section=course_section,
            instructorId=instructor_id
        )
        return course.code

    def delete_course(self, course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            course.delete()
            return True

        except ObjectDoesNotExist:
            return False

    def get_course_section(self,course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.section

        except ObjectDoesNotExist:
            raise KeyError("Course not found")

    def get_course_name(self,course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.name

        except ObjectDoesNotExist:
            raise KeyError("Course not found")

    def get_course_instructor_id(self, course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.instructorId

        except ObjectDoesNotExist:
            raise KeyError("Course not found")
