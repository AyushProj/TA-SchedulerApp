
from django.views import View
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from classes.Admin import Administrator
from classes.TA import TA
from classes.Course import Course
from classes.User import User
from classes.Office_hours import Office_hours

from SchedulerApp.models import (
    UserModel,
    UserRole,
    CourseModel,
    ReservationModel,
    OfficeHourModel,
    StaffAssignmentModel,

)


# =============================================================================
# HELPERS
# =============================================================================


def get_admin():
    """Return a domain Administrator object. No login required for acceptance tests."""
    return Administrator(email="admin@uwm.edu", first_name="Admin", last_name="User")


def render_error(msg):
    """All acceptance tests expect: status 200 and body containing 'error'."""
    return HttpResponse(f"error {msg}", status=200)


class SchedulerHomeView(View):
    def get(self, request):
        # If no active session then go to login
        user = User.get_by_id(request.session.get("user_id"))
        if not user:
            return redirect("login")

        # Redirect based on role (same logic as LoginView.post)
        if user.role == UserRole.ADMIN:
            return redirect("admin_home")

        if user.role == UserRole.TA:
            return redirect("ta_home")

        if user.role == UserRole.INSTRUCTOR:
            return redirect("instructor_home")

        # default: treat as student
        return redirect("student_home")


# =============================================================================
# ADMIN — STAFF MANAGEMENT
# =============================================================================


class LoginView(View):

    def get(self, request):
        # Clear session every time login page loads
        request.session.flush()
        return render(request, "SchedulerApp/login.html")

    def post(self, request):
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()

        # Required fields
        if not email or not password:
            return render(
                request,
                "SchedulerApp/login.html",
                {"error": "Invalid email or password."},
            )

        # Authenticate
        user = User.login(email, password)

        if user is None:
            # Invalid credentials
            return render(
                request,
                "SchedulerApp/login.html",
                {"error": "Invalid email or password."},
            )

        # Save session
        request.session["user_id"] = user.id
        request.session["user_role"] = user.role
        request.session["user_email"] = user.email

        # Redirect based on role
        if user.role == UserRole.TA:
            return redirect("ta_home")

        elif user.role == UserRole.ADMIN:
            return redirect("admin_home")

        elif user.role == UserRole.INSTRUCTOR:
            return redirect("instructor_home")

        else: return redirect("student_home")




class LogoutView(View):
    def get(self, request):
        request.session.flush()   # clears all session data safely
        return redirect("/login") # send user to the login page



class AdminHomeView(View):
    def get(self, request):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can access this page.")

        return render(request, "SchedulerApp/admin/admin_home.html", {"user": user})


class AdminStaffListView(View):
    def get(self, request):

        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")


        staff_qs = UserModel.objects.all().order_by("last_name", "first_name")


        staff_rows = []
        for s in staff_qs:

            staff_rows.append({
                "id": s.id,
                "first_name": s.first_name,
                "last_name": s.last_name,
                "email": getattr(s, "email", s.id),
                "role": getattr(s, "role", ""),
            })

        return render(
            request,
            "SchedulerApp/admin/staff.html",
            {"staff": staff_rows, "user": user},
        )

class AdminStaffCreateView(View):
    def get(self, request):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")


        return render(
            request,
            "SchedulerApp/admin/staff_create.html",
            {"user": user},
        )

    def post(self, request):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        # Retrieve form data
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        role = request.POST.get("role", "").strip()

        # Validate empty fields
        if not (email and password and first_name and last_name and role):
            return render(
                request,
                "SchedulerApp/admin/staff_create.html",
                {
                    "user": user,
                    "email": email,
                    "first_name": first_name,
                    "last_name": last_name,
                    "role": role,
                    "password": password,
                    "email_error": None,
                    "error": "All fields are required."
                },
            )

        # Check if email already exists
        if UserModel.objects.filter(email=email).exists():
            return render(
                request,
                "SchedulerApp/admin/staff_create.html",
                {
                    "user": user,
                    "email": email,
                    "first_name": first_name,
                    "last_name": last_name,
                    "role": role,
                    "password": password,
                    "email_error": "Email already exists.",
                },
            )

        # Create user via domain class
        new_user = User(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role=role,
        )

        # Domain class validation
        if new_user.error is not None:
            return render(
                request,
                "SchedulerApp/admin/staff_create.html",
                {
                    "user": user,
                    "email": email,
                    "first_name": first_name,
                    "last_name": last_name,
                    "role": role,
                    "password": password,
                    "error": new_user.error,
                    "email_error": None
                },
            )

        # ⬇⬇⬇⬇ SUCCESS: Stay on the SAME PAGE with a success banner
        return render(
            request,
            "SchedulerApp/admin/staff_create.html",
            {
                "user": user,
                "success": "Account created successfully!",
            },
        )


class AdminCourseEditView(View):
    def get(self, request, course_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        course = get_object_or_404(CourseModel, pk=course_id)

        # Resolve instructor email if possible
        instructor_email = ""
        instructor = User.get_by_id(course.instructorId)
        if instructor is not None:
            instructor_email = instructor.email

        context = {
            "user": user,
            "code": course.code,
            "name": course.name,
            "section": course.section,
            "instructor_email": instructor_email,
        }
        return render(request, "SchedulerApp/admin/edit_course.html", context)

    def post(self, request, course_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        # Grab posted values
        name = request.POST.get("name", "").strip()
        section = request.POST.get("section", "").strip()
        instructor_email = request.POST.get("instructor_email", "").strip().lower()

        # we keep the original code (primary key)
        code = course_id

        # Basic required-field check (like create_course)
        if not name or not section or not instructor_email:
            return render(
                request,
                "SchedulerApp/admin/edit_course.html",
                {
                    "user": user,
                    "code": code,
                    "name": name,
                    "section": section,
                    "instructor_email": instructor_email,
                    "error": "This field is required",
                },
            )

        # Validate instructor exists and is an INSTRUCTOR
        instructor = UserModel.objects.filter(
            email=instructor_email,
            role=UserRole.INSTRUCTOR,
        ).first()

        if not instructor:
            return render(
                request,
                "SchedulerApp/admin/edit_course.html",
                {
                    "user": user,
                    "code": code,
                    "name": name,
                    "section": section,
                    "instructor_email": instructor_email,
                    "error": "Instructor with this email was not found or is not an instructor.",
                },
            )

        # Use domain Admin object to perform the edit
        admin = get_admin()
        result = admin.edit_course(
            course_code=code,
            updated_data={
                "name": name,
                "section": section,
                "instructorId": instructor.id,
            },
        )

        if result.get("status") != "success":
            return render(
                request,
                "SchedulerApp/admin/edit_course.html",
                {
                    "user": user,
                    "code": code,
                    "name": name,
                    "section": section,
                    "instructor_email": instructor_email,
                    "error": result.get("message", "Unable to update course."),
                },
            )

        # On success, go back to course list
        return redirect("/admin/courses/")

class AdminStaffEditView(View):
    def get(self, request, staff_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        staff = get_object_or_404(UserModel, pk=staff_id)

        context = {
            "user": user,
            "staff_id": staff.id,
            "first_name": staff.first_name,
            "last_name": staff.last_name,
            "email": staff.email,
            "role": staff.role,   # shown read-only in the form
        }
        return render(request, "SchedulerApp/admin/staff_edit.html", context)

    def get(self, request, staff_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        staff = get_object_or_404(UserModel, pk=staff_id)

        context = {
            "user": user,
            "staff_id": staff.id,
            "first_name": staff.first_name,
            "last_name": staff.last_name,
            "email": staff.email,
            "role": staff.role,  # shown read-only in the form
        }
        return render(request, "SchedulerApp/admin/staff_edit.html", context)

    def post(self, request, staff_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        staff = get_object_or_404(UserModel, pk=staff_id)

        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()

        # Validate required fields
        if not first_name or not last_name or not email:
            return render(
                request,
                "SchedulerApp/admin/staff_edit.html",
                {
                    "user": user,
                    "staff_id": staff.id,
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "role": staff.role,
                    "error": "First name, last name, and email are required.",
                },
            )

        updated_fields = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
        }

        # Only update password if user typed something
        if password:
            updated_fields["password"] = password

        admin = get_admin()
        result = admin.edit_staff(staff_id=staff.id, updated_data=updated_fields)

        if result.get("status") != "success":
            return render(
                request,
                "SchedulerApp/admin/staff_edit.html",
                {
                    "user": user,
                    "staff_id": staff.id,
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "role": staff.role,
                    "error": "This field is required.",
                },
            )

        # SUCCESS — Stay on same page and show success message
        return render(
            request,
            "SchedulerApp/admin/staff_edit.html",
            {
                "user": user,
                "staff_id": staff.id,
                "first_name": first_name,
                "last_name": last_name,
                "email": email,
                "role": staff.role,
                "message": "Information updated successfully!",
            },
        )


class AdminStaffDeleteView(View):
    def get(self, request, staff_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")


        return HttpResponse("Confirm deletion")

    def post(self, request, staff_id):
        staff = get_object_or_404(UserModel, pk=staff_id)

        if staff.email == "admin@uwm.edu":
            return HttpResponse("cannot delete your own account")

        staff.delete()
        return redirect("/admin/staff/")


# =============================================================================
# ADMIN — COURSE MANAGEMENT
# =============================================================================


class AdminCourseListView(View):
    def get(self, request):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        courses_qs = CourseModel.objects.filter().order_by("name", "section")

        #Convert to simple rows for template
        course_rows = []
        for c in courses_qs:
            instructor = User.get_by_id(c.instructorId)
            course_rows.append({
                "id": c.code,
                "name": c.name,
                "section": c.section,
                "instructor_first_name": instructor.first_name,
                "instructor_last_name": instructor.last_name,
            })

        return render(
            request,
            "SchedulerApp/admin/courses.html",
            {"courses": course_rows, "user": user},
        )


class AdminCourseCreateView(View):
    def get(self, request):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        return render(
            request,
            "SchedulerApp/admin/create_course.html",
            {"user": user},
        )

    def post(self, request):
        code_str = request.POST.get("code", "").strip()
        section = request.POST.get("section", "").strip()
        name = request.POST.get("name", "").strip()
        instructor_email = request.POST.get("instructor_email", "").strip().lower()

        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        # basic validation
        if not code_str or not name or not section or not instructor_email:
            return render(
                request,
                "SchedulerApp/admin/create_course.html",
                {
                    "user": user,
                    "error": "This field is required",
                    "old": request.POST,
                },
            )


        try:
            course_code = int(code_str)
        except ValueError:
            return render(
                request,
                "SchedulerApp/admin/create_course.html",
                {
                    "user": user,
                    "error": "Course code must be an integer.",
                    "code": code_str,
                    "section": section,
                    "name": name,
                    "instructor_email": instructor_email,
                },
            )

        # find instructor by email & role
        instructor = UserModel.objects.filter(
            email=instructor_email,
            role=UserRole.INSTRUCTOR,
        ).first()

        if not instructor:
            return render(
                request,
                "SchedulerApp/admin/create_course.html",
                {
                    "user": user,
                    "error": "Instructor with this email was not found or is not an instructor.",
                    "code": code_str,
                    "section": section,
                    "name": name,
                    "instructor_email": instructor_email,
                },
            )

        # use domain Course constructor
        new_course = Course(
            course_code=course_code,
            course_section=section,
            course_name=name,
            instructor_id=instructor.id,
        )

        # if domain validation fails, show its error
        if new_course.error is not None:
            return render(
                request,
                "SchedulerApp/admin/create_course.html",
                {
                    "user": user,
                    "error": new_course.error,
                    "code": code_str,
                    "section": section,
                    "name": name,
                    "instructor_email": instructor_email,
                },
            )

        return redirect("/admin/courses/")


class AdminCourseDeleteView(View):
    def post(self, request, course_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        try:

            Course.delete_course(course_id)
        except CourseModel.DoesNotExist:
            return HttpResponse("Course not found", status=404)

        return redirect("/admin/courses/")



# Placeholder required by acceptance tests
class AdminCourseSectionAssignTaView(View):
    def _build_ta_lists(self, course):
        # TAs already assigned to this course
        assigned_qs = (
            StaffAssignmentModel.objects
            .filter(course=course)
            .select_related("staff")
            .order_by("staff__last_name", "staff__first_name")
        )
        assigned_tas = [a.staff for a in assigned_qs]

        assigned_ids = [ta.id for ta in assigned_tas]

        # TAs not yet assigned to this course
        unassigned_tas = (
            UserModel.objects
            .filter(role=UserRole.TA)
            .exclude(id__in=assigned_ids)
            .order_by("last_name", "first_name")
        )

        return assigned_tas, unassigned_tas

    def get(self, request, course_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        course = get_object_or_404(CourseModel, pk=course_id)

        assigned_tas, unassigned_tas = self._build_ta_lists(course)

        return render(
            request,
            "SchedulerApp/admin/course_section_assign_ta.html",
            {
                "course": course,
                "course_id": course_id,
                "assigned_tas": assigned_tas,
                "unassigned_tas": unassigned_tas,
                "user": user,
            },
        )

    def post(self, request, course_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        course = get_object_or_404(CourseModel, pk=course_id)

        ta_email = request.POST.get("ta_email", "").strip().lower()
        action = request.POST.get("action", "assign")

        ta = UserModel.objects.filter(email=ta_email, role=UserRole.TA).first()
        if not ta:
            assigned_tas, unassigned_tas = self._build_ta_lists(course)
            return render(
                request,
                "SchedulerApp/admin/course_section_assign_ta.html",
                {
                    "course": course,
                    "course_id": course_id,
                    "assigned_tas": assigned_tas,
                    "unassigned_tas": unassigned_tas,
                    "user": user,
                    "error": "ta with this email was not found or is not a ta.",
                },
            )

        if action == "assign":
            StaffAssignmentModel.objects.get_or_create(course=course, staff=ta)
        elif action == "unassign":
            StaffAssignmentModel.objects.filter(course=course, staff=ta).delete()

        # Reload page so lists refresh
        return redirect("admin_course_section_assign_ta", course_id=course_id)

class AdminCourseSectionAssignStaffPost(View):
    pass

class AdminCourseOfficeHoursView(View):
    def get(self, request, course_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        return HttpResponse("Course office hours placeholder")


class AdminStaffOfficeHoursView(View):
    def get(self, request, staff_id):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can perform this action.")

        return HttpResponse("Staff office hours placeholder")

class AdminOfficeHoursView(View):
    def get(self, request):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.ADMIN:
            return HttpResponseForbidden("Only admins can view this page.")

        base_qs = OfficeHourModel.objects.all()
        context = build_office_hours_week_context(user, request, base_queryset=base_qs)
        return render(request, "SchedulerApp/view_office_hours.html", context)


# =============================================================================
# ta — FULL REAL IMPLEMENTATION USING classes.ta
# =============================================================================

class TAHomeView(View):
    def get(self, request):
        user = User.get_by_id(request.session.get("user_id"))

        if not user or user.role != UserRole.TA:
            return HttpResponseForbidden("Only TAs can access this page.")

        return render(request, "SchedulerApp/ta/home.html", {"user": user})



class TAOfficeHoursView(View):
    def get(self, request):
        email = request.GET.get("email", "")
        ta = TA(email=email)
        result = ta.view_meeting_times(0)  # your ta method signature
        return HttpResponse(str(result))


class TAOfficeHoursForCourseView(View):
    def get(self, request, course_id):
        email = request.GET.get("email", "")
        ta = TA(email=email)
        oh_list = ta.view_all_staff_office_hours(course_id)
        return HttpResponse(f"Office hours for {course_id}: {len(oh_list)} found")


# ta — PROPOSE OFFICE HOURS

DAY_CHOICES = {
    "M": "Monday",
    "T": "Tuesday",
    "W": "Wednesday",
    "R": "Thursday",
    "F": "Friday",
}

class TAProposeOfficeHoursView(View):

    def get(self, request):
        user = User.get_by_id(request.session.get("user_id"))

        if not user or user.role != UserRole.TA:
            return HttpResponseForbidden("Only TAs can propose office hours.")

        assignments = StaffAssignmentModel.objects.filter(staff_id=user.id)

        # Build dropdown list: list of dict {id, name}
        courses = []
        for a in assignments:
            course = a.course
            courses.append({
                "id": course.code,
                "name": f"{course.code} - {course.name} ({course.section})"
            })

        return render(
            request,
            "SchedulerApp/ta/propose_office_hour.html",
            {"user": user, "courses": courses}
        )

    def post(self, request):
        user = User.get_by_id(request.session.get("user_id"))

        if not user or user.role != UserRole.TA:
            return HttpResponseForbidden("Only TAs can propose office hours.")

        course_ids = request.POST.getlist("course_id")  # can be 1, or many
        day = request.POST.get("day_of_week", "").strip()
        start_time = request.POST.get("start_time", "").strip()
        end_time = request.POST.get("end_time", "").strip()
        software = request.POST.get("software", "").strip()

        # Re-build courses list for re-render
        assignments = StaffAssignmentModel.objects.filter(staff_id=user.id)
        courses = [
            {
                "id": a.course.code,
                "name": f"{a.course.code} - {a.course.name} ({a.course.section})",
            }
            for a in assignments
        ]

        # ---------------- VALIDATION ----------------
        errors = {}

        if not course_ids:
            errors["course_id"] = "Please select a course."
        if not day:
            errors["day_of_week"] = "Please select a day."
        if not start_time:
            errors["start_time"] = "Please enter start time."
        if not end_time:
            errors["end_time"] = "Please enter end time."
        if not software:
            errors["software"] = "Please choose a software."

        import datetime
        if start_time and end_time and "start_time" not in errors and "end_time" not in errors:
            try:
                start = datetime.datetime.strptime(start_time, "%H:%M").time()
                end = datetime.datetime.strptime(end_time, "%H:%M").time()
                if end <= start:
                    errors["end_time"] = "End time must be later than start time."
            except ValueError:
                errors["start_time"] = "Invalid time format."
                errors["end_time"] = "Invalid time format."

        if errors:
            return render(
                request,
                "SchedulerApp/ta/propose_office_hour.html",
                {
                    "user": user,
                    "courses": courses,
                    "errors": errors,
                    "old": request.POST,
                },
            )

        for course_id in course_ids:
            try:
                course = CourseModel.objects.get(code=course_id)
            except CourseModel.DoesNotExist:
                errors["course_id"] = "Invalid course."
                return render(
                    request,
                    "SchedulerApp/ta/propose_office_hour.html",
                    {
                        "user": user,
                        "courses": courses,
                        "errors": errors,
                        "old": request.POST,
                    },
                )

        # ---------------- SAVE TO DATABASE ----------------

        office_hour_id = Office_hours.propose(
            staff_id=user.id,
            course_ids=course_ids,
            start_time=start,
            end_time=end,
            day_of_week=DAY_CHOICES[day],
            location=software,
            status="PENDING",
        )

        # SUCCESS — show success banner
        return render(
            request,
            "SchedulerApp/ta/propose_office_hour.html",
            {
                "user": user,
                "courses": courses,
                "success": f"Office Hour submitted successfully! (ID: {office_hour_id})",
            },
        )


class TAUpcomingReservationsView(View):
    def get(self, request):
        # Logged-in user from session
        user = User.get_by_id(request.session.get("user_id"))

        # Only TAs can see this page
        if not user or user.role != UserRole.TA:
            return HttpResponseForbidden("Only TAs can view this page.")

        now = timezone.now()

        # Upcoming reservations:
        #   - For this ta
        #   - status == "Reserved"
        #   - start_time in the future
        #   - ordered by start_time
        reservations_qs = (
            ReservationModel.objects
            .filter(
                office_hour__staff_id=user.id,
                status="Reserved",  # <-- status field on Reservation model
                start_time__gte=now,
            )
            .select_related("office_hour", "student")
            .order_by("start_time")
        )

        reservation_rows = []
        for r in reservations_qs:
            oh = r.office_hour

            # try to resolve course info (office_hour.course_id -> CourseModel.code)
            course = CourseModel.objects.filter(code=oh.course_id).first()

            reservation_rows.append({
                "id": r.id,
                "student_name": f"{r.student.first_name} {r.student.last_name}",
                "student_email": r.student.email,
                "course_code": course.code if course else oh.course_id,
                "course_name": course.name if course else "",
                "day_of_week": oh.day_of_week,
                "location": oh.location,
                "start": r.start_time,
                "end": r.end_time,
            })

        return render(
            request,
            "SchedulerApp/ta/upcoming_reservations.html",
            {
                "reservations": reservation_rows,
                "user": user,
            },
        )
class TARecordAttendanceView(View):
    def post(self, request):
        email = request.POST.get("email", "")
        student_id = int(request.POST.get("student_id", 0))
        reservation_id = int(request.POST.get("reservation_id", 0))
        status = request.POST.get("attendance", "")

        ta = TA(email=email)
        result = ta.record_attendance(student_id, reservation_id, status)
        return HttpResponse(str(result))


# =============================================================================
# INSTRUCTOR — PLACEHOLDERS ONLY
# =============================================================================

class InstructorHomeView(View):
    def get(self, request):
        return HttpResponse("Instructor home")


class InstructorOfficeHoursView(View):
    def get(self, request):
        user = User.get_by_id(request.session.get("user_id"))
        if not user or user.role != UserRole.INSTRUCTOR:
            return HttpResponseForbidden("Only instructors can view this page.")

        # Base: only OH for this instructor (they can still filter further)
        base_qs = OfficeHourModel.objects.filter(staff_id=user.id)
        context = build_office_hours_week_context(user, request, base_queryset=base_qs)
        return render(request, "SchedulerApp/office_hours.html", context)


class InstructorOfficeHoursCreateView(View):
    def get(self, request, course_id):
        return HttpResponse("Instructor OH create")

    def post(self, request, course_id):
        return HttpResponse("Instructor OH created")


class InstructorOfficeHourPendingView(View):
    def get(self, request, course_id, hour_id):
        return HttpResponse("Pending OH view")


class InstructorOfficeHourApproveView(View):
    def get(self, request, course_id, hour_id):
        return HttpResponse("Approve OH")


class InstructorStudentListView(View):
    def get(self, request, course_id):
        return HttpResponse("Student list")


class InstructorStudentCreateView(View):
    def get(self, request, course_id):
        return HttpResponse("Create student form")

    def post(self, request, course_id):
        return HttpResponse("Student created")


class InstructorStudentEditView(View):
    def get(self, request, course_id, student_id):
        return HttpResponse("Edit student")

    def post(self, request, course_id, student_id):
        return HttpResponse("Saved student")


class InstructorReportTardyView(View):
    def get(self, request):
        return HttpResponse("Tardy report")


class InstructorReportNoShowView(View):
    def get(self, request):
        return HttpResponse("No-show report")


class InstructorReportCreateView(View):
    def get(self, request):
        return HttpResponse("Create report form")

    def post(self, request):
        return HttpResponse("Report created")


class InstructorUpcomingReservationsView(View):
    def get(self, request):
        return HttpResponse("Upcoming instructor reservations")


class InstructorAvailabilityView(View):
    def get(self, request, instructor_id):
        return HttpResponse("Instructor availability")


# =============================================================================
# STUDENT — PLACEHOLDERS
# =============================================================================

class StudentHomeView(View):
    def get(self, request):
        return HttpResponse("Student home")


class StudentOfficeHourView(View):
    def get(self, request):
        return HttpResponse("Student office hour view")


class StudentUpcomingReservationView(View):
    def get(self, request):
        return HttpResponse("Student upcoming reservations")


# =============================================================================
# RESERVATIONS
# =============================================================================

class CreateReservationView(View):
    def get(self, request, office_hour_id):
        return HttpResponse("ReservationModel created")


class CancelReservationView(View):
    def get(self, request, reservation_id):
        return HttpResponse("Reservation cancelled")




# =============================================================================
# Herlper methods
# =============================================================================

def build_office_hours_week_context(user, request, base_queryset=None):
    """
    Build context for a week-style office hours view, with:
    - 15-minute time slots as rows
    - Mon–Fri as columns
    - Filter by course or staff email
    - Hover tooltip: staff name + assigned courses
    """

    # ---- Filters from query string ----
    course_code = request.GET.get("course", "").strip()
    staff_email = request.GET.get("staff", "").strip()

    # ---- Base queryset ----
    oh_qs = (
        base_queryset
        or OfficeHourModel.objects.all()
    )
    oh_qs = oh_qs.select_related("staff_id").prefetch_related("course_assignments__course")

    # Apply filters
    if course_code:
        oh_qs = oh_qs.filter(course_assignments__course__code=course_code)
    if staff_email:
        oh_qs = oh_qs.filter(staff_id__email=staff_email)

    oh_qs = oh_qs.order_by("day_of_week", "start_time")

    # ---- Course dropdown options ----
    course_qs = (
        CourseModel.objects
        .filter(office_hours__isnull=False)
        .distinct()
        .order_by("code")
    )
    courses = [
        {
            "code": c.code,
            "label": f"{c.code} - {c.name} ({c.section})",
        }
        for c in course_qs
    ]

    # ---- Staff dropdown options ----
    staff_qs = (
        UserModel.objects
        .filter(officehourmodel__isnull=False)
        .filter(role__in=[UserRole.TA, UserRole.INSTRUCTOR])
        .distinct()
        .order_by("last_name", "first_name")
    )
    staff_list = [
        {
            "email": s.email,
            "label": f"{s.first_name} {s.last_name} ({s.email})",
        }
        for s in staff_qs
    ]

    # ---- Time range (min/max across filtered OHs) ----
    if oh_qs.exists():
        min_start = min(oh.start_time for oh in oh_qs)
        max_end = max(oh.end_time for oh in oh_qs)
    else:
        # Default grid 08:00–18:00 if no office hours
        min_start = datetime.time(8, 0)
        max_end = datetime.time(18, 0)

    def round_down_to_15(t: datetime.time) -> datetime.time:
        return t.replace(
            minute=(t.minute // 15) * 15,
            second=0,
            microsecond=0,
        )

    def round_up_to_15(t: datetime.time) -> datetime.time:
        total_minutes = t.hour * 60 + t.minute
        total_minutes = ((total_minutes + 14) // 15) * 15
        hour = total_minutes // 60
        minute = total_minutes % 60
        if hour >= 24:
            hour = 23
            minute = 45
        return t.replace(hour=hour, minute=minute, second=0, microsecond=0)

    start_t = round_down_to_15(min_start)
    end_t = round_up_to_15(max_end)

    # ---- Build 15-minute time slots ----
    slots = []
    cur_dt = datetime.datetime.combine(datetime.date.today(), start_t)
    end_dt = datetime.datetime.combine(datetime.date.today(), end_t)

    while cur_dt <= end_dt:
        slots.append(cur_dt.time())
        cur_dt += datetime.timedelta(minutes=15)

    time_slots = [t.strftime("%H:%M") for t in slots]

    # ---- Days for columns (Mon–Fri) ----
    days = [
        {"code": "M", "label": "Mon"},
        {"code": "T", "label": "Tue"},
        {"code": "W", "label": "Wed"},
        {"code": "R", "label": "Thu"},
        {"code": "F", "label": "Fri"},
    ]

    # Normalize possible full names to your M/T/W/R/F codes
    day_code_map = {
        "Monday": "M",
        "Tuesday": "T",
        "Wednesday": "W",
        "Thursday": "R",
        "Friday": "F",
        "Saturday": "Sa",
        "Sunday": "Su",
    }

    # ---- Map (day_code, time_str) -> list of OH entries ----
    cell_map = defaultdict(list)

    for oh in oh_qs:
        staff_name = f"{oh.staff_id.first_name} {oh.staff_id.last_name}"

        # Courses via CourseOfficeHourAssignmentModel
        assigned_courses = [
            f"{a.course.code} ({a.course.section})"
            for a in oh.course_assignments.all()
        ]

        day_code = oh.day_of_week
        if day_code in day_code_map:
            day_code = day_code_map[day_code]

        # Covered slots for this office hour
        oh_start_dt = datetime.datetime.combine(
            datetime.date.today(),
            round_down_to_15(oh.start_time),
        )
        oh_end_dt = datetime.datetime.combine(
            datetime.date.today(),
            round_up_to_15(oh.end_time),
        )

        cur = oh_start_dt
        while cur < oh_end_dt:
            key = (day_code, cur.time().strftime("%H:%M"))
            cell_map[key].append(
                {
                    "staff_name": staff_name,
                    "courses": assigned_courses,
                    "location": oh.location,
                    "status": oh.status,
                }
            )
            cur += datetime.timedelta(minutes=15)

    # ---- Build rows for template ----
    rows = []
    for ts in time_slots:
        row_cells = []
        for d in days:
            entries = cell_map.get((d["code"], ts), [])
            tooltip_parts = []
            for e in entries:
                courses_str = ", ".join(e["courses"]) if e["courses"] else "No courses"
                tooltip_parts.append(f"{e['staff_name']} — {courses_str}")
            tooltip = " | ".join(tooltip_parts)
            row_cells.append(
                {
                    "day_code": d["code"],
                    "entries": entries,
                    "tooltip": tooltip,
                }
            )
        rows.append(
            {
                "time": ts,
                "cells": row_cells,
            }
        )

    context = {
        "user": user,
        "days": days,
        "rows": rows,
        "courses": courses,
        "staff_list": staff_list,
        "selected_course": course_code,
        "selected_staff": staff_email,
    }
    return context

