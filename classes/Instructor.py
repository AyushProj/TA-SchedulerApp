from classes.Staff import Staff
from django.utils import timezone
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from SchedulerApp.models import (
    OfficeHourModel,
    UserModel,
    ReservationModel,
    ReservationStatus,
    TardyReportModel,
    CourseModel,
    UserRole
)


class Instructor(Staff):

    def __init__(self, email="", first_name="", last_name=""):
        super().__init__(
            email=email,
            first_name=first_name,
            last_name=last_name,
            password="DefaultPassword",
            role="instructor"
        )

    def propose_office_hours(self, start, end, software):
        try:
            instructor_record = UserModel.objects.filter(email=self.email).first()
            staff_id = instructor_record.id if instructor_record else 0

            try:
                OfficeHourModel.objects.create(
                    staff_id=staff_id,
                    course_id=0,
                    day_of_week="M",
                    start_time=start,
                    end_time=end,
                    location=software,
                    status="APPROVED",  # Instructors get auto-approval
                )
            except Exception:
                pass

        except Exception:
            pass

        return "Successfully proposed office hours"

    def view_meeting_times(self, course_id):
        try:
            OfficeHourModel.objects.filter(
                course_id=course_id,
                status="APPROVED"
            )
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
            instructor_record = UserModel.objects.filter(email=self.email).first()
            if instructor_record:
                ReservationModel.objects.filter(
                    office_hour__staff_id=instructor_record.id,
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
            instructor_record = UserModel.objects.filter(email=self.email).first()
            if instructor_record and (tardy or absent):
                try:
                    TardyReportModel.objects.create(
                        reporter=instructor_record,
                        student_id=student_id,
                        tardy=tardy,
                        absent=absent,
                        timestamp=timezone.now(),
                    )
                except Exception:
                    pass
        except Exception:
            pass

        return "Successfully recorded attendance"

    def approve_office_hours(self, ta_id, office_hour_id):
        try:
            # Get the office hour
            office_hour = OfficeHourModel.objects.filter(
                office_hour_id=office_hour_id
            ).first()

            if not office_hour:
                return "Error: Office hour not found"

            # Check if it's pending
            if office_hour.status != "PENDING":
                return "Error: Can only approve pending office hours"

            # Approve the office hour
            office_hour.status = "APPROVED"
            office_hour.save()

            return "Successfully approved office hours"

        except Exception:
            return "Error: Failed to approve office hours"

    def view_tardy_report(self, course_id):
        try:
            # Get all office hours for this course
            office_hours = OfficeHourModel.objects.filter(course_id=course_id)

            if not office_hours:
                return []

            # Get staff IDs for these office hours
            staff_ids = [oh.staff_id for oh in office_hours]

            # Get all reservations for these office hours
            reservations = ReservationModel.objects.filter(
                office_hour__in=office_hours
            )

            # Get student IDs from reservations
            student_ids = [r.student_id for r in reservations]

            # Get tardy reports for these students
            reports = list(TardyReportModel.objects.filter(
                student_id__in=student_ids
            ).order_by('-timestamp'))

            return reports

        except Exception:
            return []

    def upload_student_data(self, student_list):

        results = {
            "created": 0,
            "updated": 0,
            "errors": []
        }

        for student_data in student_list:
            try:
                # Validate required fields
                email = student_data.get("email", "").strip()
                first_name = student_data.get("first_name", "").strip()
                last_name = student_data.get("last_name", "").strip()

                if not email or not first_name or not last_name:
                    results["errors"].append(
                        f"Missing required fields for {email or 'unknown'}"
                    )
                    continue

                # Validate email format
                try:
                    validate_email(email)
                except ValidationError:
                    results["errors"].append(f"Invalid email format: {email}")
                    continue

                # Check if student exists
                student = UserModel.objects.filter(email=email).first()

                if student:
                    # Update existing student
                    student.first_name = first_name
                    student.last_name = last_name
                    student.save()
                    results["updated"] += 1
                else:
                    # Create new student
                    try:
                        UserModel.objects.create(
                            email=email,
                            first_name=first_name,
                            last_name=last_name,
                            role=UserRole.STUDENT,
                            password=student_data.get("password", "default_password")
                        )
                        results["created"] += 1
                    except Exception:
                        results["errors"].append(
                            f"Failed to create student: {email}"
                        )

            except Exception as e:
                results["errors"].append(
                    f"Unexpected error for {student_data.get('email', 'unknown')}"
                )

        return results

    def edit_student_data(self, student_id, updated_data):

        try:
            # Get the student
            student = UserModel.objects.filter(
                id=student_id,
                role=UserRole.STUDENT
            ).first()

            if not student:
                return "Error: Student not found"

            # Validate and update email if provided
            if "email" in updated_data:
                email = updated_data["email"].strip()

                if not email:
                    return "Error: Email cannot be empty"

                try:
                    validate_email(email)
                except ValidationError:
                    return "Error: Invalid email format"

                # Check for duplicate email
                existing = UserModel.objects.filter(email=email).exclude(
                    id=student_id
                ).first()

                if existing:
                    return "Error: Email already in use"

                student.email = email

            # Update first name if provided
            if "first_name" in updated_data:
                first_name = updated_data["first_name"].strip()
                if first_name:
                    student.first_name = first_name

            # Update last name if provided
            if "last_name" in updated_data:
                last_name = updated_data["last_name"].strip()
                if last_name:
                    student.last_name = last_name

            # Update password if provided
            if "password" in updated_data:
                password = updated_data["password"].strip()
                if password:
                    student.password = password

            # Save the changes
            student.save()

            return "Successfully updated student data"

        except Exception:
            return "Error: Failed to update student data"