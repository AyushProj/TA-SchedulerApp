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
    StudentEnrollmentModel,
    UserRole
)


class Instructor(Staff):
    """
    Instructor class with full teaching staff capabilities.
    Updated to work with ForeignKey relationships in models.
    """

    def __init__(self, email="", first_name="", last_name=""):
        super().__init__(
            email=email,
            first_name=first_name,
            last_name=last_name,
            password="pass", #Putting this as pass for now -> will change later
            role=UserRole.INSTRUCTOR
        )

    def propose_office_hours(self, start, end, software):
        """
        Propose office hours. Instructor proposals are auto-approved.
        Updated to use ForeignKey relationships.
        """
        try:
            # Get instructor record (ForeignKey requires object, not ID)
            instructor_record = UserModel.objects.filter(email=self.email).first()

            if not instructor_record:
                return "Error: Instructor not found"

            # Get default course (or pass course_id as parameter)
            try:
                course = CourseModel.objects.first()  # Get any course for now

                if not course:
                    return "Error: No course available"

                # Create office hour with ForeignKey objects
                OfficeHourModel.objects.create(
                    staff_id=instructor_record,  # Pass UserModel object
                    course_id=course,  # Pass CourseModel object
                    day_of_week="M",
                    start_time=start,
                    end_time=end,
                    location=software,
                    status="APPROVED",  # Instructors get auto-approval
                )
            except Exception as e:
                return f"Error: Failed to create office hour - {str(e)}"

        except Exception as e:
            return f"Error: {str(e)}"

        return "Successfully proposed office hours"

    def view_meeting_times(self, course_id):
        """
        View approved office hours for a course.
        Updated to work with ForeignKey course_id.
        """
        try:
            # Get course object
            course = CourseModel.objects.filter(code=course_id).first()

            if not course:
                return []

            # Filter using ForeignKey object
            office_hours = OfficeHourModel.objects.filter(
                course_id=course,
                status="APPROVED"
            )

            return list(office_hours)

        except Exception:
            return []

    def view_all_staff_office_hours(self, course_id):
        """
        View all staff office hours for a course.
        Updated to work with ForeignKey course_id.
        """
        try:
            # Get course object
            course = CourseModel.objects.filter(code=course_id).first()

            if not course:
                return []

            # Filter using ForeignKey object
            return list(OfficeHourModel.objects.filter(course_id=course))
        except Exception:
            return []

    def view_upcoming_reservations(self):
        """
        View upcoming reservations for instructor's office hours.
        Updated to work with ForeignKey staff_id.
        """
        now = timezone.now()

        try:
            # Get instructor record
            instructor_record = UserModel.objects.filter(email=self.email).first()

            if instructor_record:
                # Filter using ForeignKey relationship
                reservations = ReservationModel.objects.filter(
                    office_hour__staff_id=instructor_record,  # Use object, not ID
                    start_time__gte=now,
                )
                return list(reservations)
            else:
                return []
        except Exception:
            return []

    def record_attendance(self, student_id, reservation_id, attendance):
        """
        Record attendance for a student reservation.
        Creates tardy reports when necessary.
        """
        att = (attendance or "").lower().strip()

        new_status = ReservationStatus.RESERVED
        tardy = False
        absent = False

        if att == "attended":
            new_status = ReservationStatus.ATTENDED
        elif att == "tardy":
            tardy = True
            new_status = ReservationStatus.RESERVED  # Keep as reserved but create report
        elif att == "absent":
            new_status = ReservationStatus.ABSENT
            absent = True

        try:
            # Update reservation status
            r = ReservationModel.objects.filter(pk=reservation_id).first()
            if r:
                r.status = new_status
                r.save()
        except Exception:
            pass

        try:
            # Create tardy report if needed
            instructor_record = UserModel.objects.filter(email=self.email).first()

            if instructor_record and (tardy or absent):
                try:
                    TardyReportModel.objects.create(
                        reporter=instructor_record,  # ForeignKey requires object
                        student_id=student_id,  # This is IntegerField in model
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
        """
        Approve or deny TA-proposed office hours.
        """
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

        except Exception as e:
            return f"Error: Failed to approve office hours - {str(e)}"

    def view_tardy_report(self, course_id):
        """
        View tardy and absence reports for students in a course.
        Updated to work with ForeignKey course_id.
        """
        try:
            # Get course object
            course = CourseModel.objects.filter(code=course_id).first()

            if not course:
                return []

            # Get all office hours for this course using ForeignKey
            office_hours = OfficeHourModel.objects.filter(course_id=course)

            if not office_hours.exists():
                return []

            # Get all reservations for these office hours
            reservations = ReservationModel.objects.filter(
                office_hour__in=office_hours
            )

            # Get student IDs from reservations
            # student is ForeignKey, so access student.id
            student_ids = [r.student.id for r in reservations]

            # Get tardy reports for these students
            # student_id in TardyReportModel is IntegerField
            reports = list(TardyReportModel.objects.filter(
                student_id__in=student_ids
            ).order_by('-timestamp'))

            return reports

        except Exception as e:
            return []

    def upload_student_data(self, student_list):
        """
        Upload/import student data in bulk.
        """
        results = {
            "created": 0,  # new student Users created
            "linked": 0,  # student–course links created/found
            "errors": [],
        }

        # Find the course once
        course = CourseModel.objects.filter(code=course_code).first()
        if not course:
            results["errors"].append(f"Course with code {course_code} not found.")
            return results

        for raw_email in email_list:
            try:
                email = (raw_email or "").strip()
                if not email:
                    continue  # skip empty lines

                # Validate email format
                try:
                    validate_email(email)
                except ValidationError:
                    results["errors"].append(f"Invalid email format: {email}")
                    continue

                # Look for existing student (do NOT change their data)
                student = UserModel.objects.filter(
                    email=email,
                    role=UserRole.STUDENT
                ).first()

                # If not found, create a new student with temp password
                if not student:
                    temp_password = (raw_email)
                    # temp_password = "".join(
                    #     secrets.choice(string.ascii_letters + string.digits)
                    #     for _ in range(12)
                    # ) return it if we will get feedback to enable this feature to generate a temp password

                    try:
                        student = UserModel.objects.create(
                            email=email,
                            password=temp_password,
                            first_name="",
                            last_name="",
                            role=UserRole.STUDENT,
                        )
                        results["created"] += 1
                    except Exception as e:
                        results["errors"].append(
                            f"Failed to create student: {email} - {str(e)}"
                        )
                        continue

                # Do NOT change existing student's name/password
                # Just make sure they are assigned to this course
                StudentEnrollmentModel.objects.get_or_create(
                    student=student,
                    course=course,
                )
                results["linked"] += 1

            except Exception:
                results["errors"].append(
                    f"Unexpected error for {student_data.get('email', 'unknown')}: {str(e)}"
                )

        return results

    def edit_student_data(self, student_id, updated_data):
        """
        Edit individual student information including password reset.
        Validates all required fields and returns appropriate error messages.
        """
        try:
            # Get the student
            student = UserModel.objects.filter(
                id=student_id,
                role=UserRole.STUDENT
            ).first()

            if not student:
                return "Error: Student not found"

            # Check if ALL required fields are present and not empty
            email = updated_data.get("email", "").strip()
            first_name = updated_data.get("first_name", "").strip()
            last_name = updated_data.get("last_name", "").strip()

            # Validate that all required fields have values
            if not email or not first_name or not last_name:
                return "Error: This field is required"

            # Validate email format
            try:
                validate_email(email)
            except ValidationError:
                return "Error: Invalid email format"

            # Check for duplicate email (excluding current student)
            existing = UserModel.objects.filter(email=email).exclude(
                id=student_id
            ).first()

            if existing:
                return "Error: Email already in use"

            # Update all fields
            student.email = email
            student.first_name = first_name
            student.last_name = last_name

            # Update password if provided (optional field)
            if "password" in updated_data:
                password = updated_data.get("password", "").strip()
                if password:  # Only update if password is not empty
                    student.password = password

            # Save the changes
            student.save()

            return "Successfully updated student data"

        except Exception as e:
            return f"Error: Failed to update student data - {str(e)}"