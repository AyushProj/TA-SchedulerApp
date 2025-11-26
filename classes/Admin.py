from classes.User import User

class Administrator(User):
    # default constructor
    def __init__(self, first_name, last_name):
        pass

    def create_course(self, course_code, course_name, section):
        pass

    def create_staff_account(self, email, role):
        pass

    def delete_account(self, user_id):
        pass

    def edit_account(self, user_id, updated_data):
        pass

    def assign_staff_to_section(self, staff_id, course_section_id):
        pass

    def view_course_schedule(self, course_id):
        pass

    def view_staff_schedule(self, staff_id):
        pass 

