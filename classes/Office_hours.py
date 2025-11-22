from SchedulerApp.models import OfficeHourModel

class OfficeHours:

    def propose(self, staff_id, course_id, day_of_week, start_time, end_time, location):
        office_hour = OfficeHourModel.objects.create(
            staff_id=staff_id,
            course_id=course_id,
            day_of_week=day_of_week,
            start_time=start_time,
            end_time=end_time,
            location=location,
            status='PENDING'
        )

        return office_hour


    def approve(self, office_hour_id):
        office_hour = OfficeHourModel.objects.get(id=office_hour_id)
        office_hour.status = "APPROVED"
        office_hour.save()
        return office_hour

    def deny(self,office_hour_id):
        office_hour = OfficeHourModel.objects.get(id=office_hour_id)
        office_hour.status = "DENIED"
        office_hour.save()
        return office_hour

    def delete(self, office_hour_id):
        office_hour = OfficeHourModel.objects.get(id=office_hour_id)
        office_hour.delete()
        return True

    def get_staff_id(self, office_hour_id):
        return OfficeHourModel.objects.get(id=office_hour_id).staff_id

    def get_course_id(self, office_hour_id):
        return OfficeHourModel.objects.get(id=office_hour_id).course_id

    def get_start_time(self, office_hour_id):
        return OfficeHourModel.objects.get(id=office_hour_id).start_time

    def get_end_time(self, office_hour_id):
        return OfficeHourModel.objects.get(id=office_hour_id).end_time

    def get_day_of_week(self, office_hour_id):
        return OfficeHourModel.objects.get(id=office_hour_id).day_of_week



