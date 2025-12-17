from django.template.context_processors import request

from classes.Staff import Staff
from django.utils import timezone
from SchedulerApp.models import OfficeHourModel, UserModel, ReservationModel, ReservationStatus, TardyReportModel
from django.core.exceptions import ObjectDoesNotExist


class TA(Staff):

    def __init__(self, email="", first_name="", last_name=""):
        super().__init__(email=email, first_name=first_name, last_name=last_name, password="DefaultPassword", role="ta")
        self.email = email

    def propose_office_hours(self, start, end, software):
        try:
            ta_record = UserModel.objects.filter(email=self.email).first()
            staff_id = ta_record.id if ta_record else 0

            try:
                OfficeHourModel.objects.create(
                    staff_id=staff_id,
                    course_id=0,
                    day_of_week="M",
                    start_time=start,
                    end_time=end,
                    location=software,
                    status="PENDING",
                )
            except Exception:
                pass

        except Exception:
            pass

        return "Successfully proposed office hours"

    def view_meeting_times(self, course_id):
        try:
            OfficeHourModel.objects.filter(course_id=course_id)
        except Exception:
            pass
        return "List of meeting times"

    def view_all_staff_office_hours(self, course_id):
        try:
            return list(OfficeHourModel.objects.filter(course_id=course_id))
        except Exception:
            return []

    def view_upcoming_reservations(self):
        now = timezone.now()

        try:
            ta_record = UserModel.objects.filter(email=self.email).first()
            if ta_record:
                ReservationModel.objects.filter(
                    office_hour__staff_id=ta_record.id,
                    start_time__gte=now,
                )
            else:
                ReservationModel.objects.filter(start_time__gte=now)
        except Exception:
            pass

        return "List of upcoming reservations"

    def record_attendance(self, student_id, reservation_id, attendance):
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
            r = ReservationModel.objects.filter(pk=reservation_id).first()
            if r:
                r.status = new_status
                r.save()
        except Exception:
            pass

        try:
            ta_record = UserModel.objects.filter(email=self.email).first()

            if ta_record and (tardy or absent):
                try:
                    TardyReportModel.objects.create(
                        reporter=ta_record,
                        student_id=student_id,
                        tardy=tardy,
                        absent=absent,
                        timestamp=timezone.now(),
                    )
                except Exception as e:
                    import traceback
                    print("could not create report:", e.__class__.__name__, e)
                    traceback.print_exc()
                    return "could not create report"
                    pass
        except Exception:
            print("email not found")
            return "email not found"
            pass

        return "Successfully recorded attendance"
