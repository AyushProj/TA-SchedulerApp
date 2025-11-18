import datetime

class Reservation:
    def __init__(self, reservation_id: int, startTime: datetime, endTime: datetime, staff_id: int, student_id: int):
        self.reservation_id = reservation_id
        self.startTime = startTime
        self.endTime = endTime
        self.staff_id = staff_id
        self.student_id = student_id



    def crateReservation(self):
        return

