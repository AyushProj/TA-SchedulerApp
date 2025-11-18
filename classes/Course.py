class Course:
    def __init__(self, course_id: int, name: str, code: str, description: str = ""):
        self.course_id = course_id
        self.name = name
        self.code = code
        self.description = description


    def create_course(self):
        return True

    def delete_course(self):
        return True

    def get_course_id(self):
        return self.course_id

    def get_course_name(self):
        return self.name

    def get_course_code(self):
        return self.code
