class OfficeHour:
    def __init__(self, staff_id, course_id, start_time, end_time, location):
        self.staff_id = staff_id
        self.course_id = course_id
        self.start_time = start_time
        self.end_time = end_time
        self.location = location

    def approve(self):
        pass

    def deny(self):
        pass

    def update_time(self, new_start_time, new_end_time):
        pass

    def update_location(self, new_location):
        pass