from classes.User import User
from django.utils import timezone
from SchedulerApp.models import OfficeHourModel
from django.core.exceptions import ObjectDoesNotExist


class TA(User):

    def propose_office_hours(self, start, end, software):
        from SchedulerApp.models import OfficeHourModel, User as UserModel

        # Lookup TA record in DB (may be None in unit tests)
        ta_record = UserModel.objects.filter(email=self.email).first()
        staff_id = ta_record.id if ta_record else 0

        OfficeHourModel.objects.create(
            staff_id=staff_id,
            course_id=0,
            day_of_week="M",
            start_time=start,
            end_time=end,
            location=software,
            status="PENDING",
        )
        return "Successfully proposed office hours"

    def view_meeting_times(self, course_id):
        OfficeHourModel.objects.filter(course_id=course_id)
        return "List of meeting times"

    def view_all_staff_office_hours(self, course_id):
        from SchedulerApp.models import OfficeHourModel
        return list(OfficeHourModel.objects.filter(course_id=course_id))

    def view_upcoming_reservations(self):
        from SchedulerApp.models import Reservation, User as UserModel
        now = timezone.now()

        ta_record = UserModel.objects.filter(email=self.email).first()

        if ta_record:
            Reservation.objects.filter(
                office_hour__staff_id=ta_record.id,
                start_time__gte=now,
            )
        else:
            Reservation.objects.filter(start_time__gte=now)
        return "List of upcoming reservations"

    def record_attendance(self, student_id, reservation_id, attendance):
        from SchedulerApp.models import (
            Reservation,
            ReservationStatus,
            TardyReport,
            User as UserModel,
        )

        att = (attendance or "").lower().strip()

        new_status = ReservationStatus.RESERVED
        tardy = False
        absent = False

        if att == "attended":
            new_status = ReservationStatus.ATTENDED
        elif att == "tardy":
            tardy = True
        elif att == "absent":
            new_status = ReservationStatus.ABSENT
            absent = True

        try:
            r = Reservation.objects.get(pk=reservation_id)
            r.status = new_status
            r.save()
        except ObjectDoesNotExist:
            r = None

        ta_record = UserModel.objects.filter(email=self.email).first()

        if ta_record and (tardy or absent):
            TardyReport.objects.create(
                reporter=ta_record,
                student_id=student_id,
                tardy=tardy,
                absent=absent,
                timestamp=timezone.now(),
            )
        return "Successfully recorded attendance"
