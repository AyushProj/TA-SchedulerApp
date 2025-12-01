from SchedulerApp.models import CourseModel


class Course:

    def create_course(self, course_code, course_name, course_section, instructor_id):

        # simple validations
        if not isinstance(course_code, int):
            raise ValueError("course_code must be an integer")

        if not isinstance(course_name, str) or not course_name.strip():
            raise ValueError("course_name must be a non-empty string")

        if not isinstance(course_section, str) or not course_section.strip():
            raise ValueError("course_section must be a non-empty string")

        if not isinstance(instructor_id, int):
            raise ValueError("instructor_id must be an integer")

        # create entry
        course = CourseModel.objects.create(
            code=course_code,
            name=course_name.strip(),
            section=course_section.strip(),
            instructorId=instructor_id,
        )
        return course.code

    def delete_course(self, course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            course.delete()
            return True
        except CourseModel.DoesNotExist:
            return False

    def get_course_name(self, course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.name
        except CourseModel.DoesNotExist:
            raise KeyError("Course not found")

    def get_course_section(self, course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.section
        except CourseModel.DoesNotExist:
            raise KeyError("Course not found")

    def get_course_instructor_id(self, course_code):
        try:
            course = CourseModel.objects.get(code=course_code)
            return course.instructorId
        except CourseModel.DoesNotExist:
            raise KeyError("Course not found")
