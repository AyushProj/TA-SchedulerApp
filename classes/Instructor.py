from Staff import Staff

class Instructor(Staff):

    #staff methods
    def propose_office_hours(self, start, end, software):
        pass

    def view_meeting_times(self, course_id):
        pass

    def view_all_staff_office_hours(self, course_id):
        pass

    def view_upcoming_reservations(self):
        pass

    def record_attendance(self, student_id, reservation_id, attendance):
        pass
    #end staff methods
    def approve_office_hours(self, ta_id, office_hour_id):
        pass

    def view_tardy_report(self, course_id):
        pass

    def upload_student_data(self, student_list):
        pass

    def edit_student_data(self, student_id, updated_data):
        pass