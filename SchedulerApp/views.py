from django.shortcuts import render
from django.http import HttpResponse

# Helper: always return base.html
def base_page(request):
    return render(request, "SchedulerApp/base.html")


# ======================
# Main
# ======================

def scheduler_home(request):
    return base_page(request)

# ======================
# Admin
# ======================

def admin_home(request):
    return base_page(request)

def admin_staff_list(request):
    return base_page(request)

def admin_staff_create(request):
    return render(request, "SchedulerApp/admin/staff_create.html")

def admin_staff_edit(request, staff_id):
    return base_page(request)

def admin_staff_delete(request, staff_id):
    return base_page(request)

def admin_course_list(request):
    return base_page(request)

def admin_course_create(request):
    return base_page(request)

def admin_course_edit(request, course_id):
    return base_page(request)

def admin_course_delete(request, course_id):
    return base_page(request)

def admin_course_section_list(request, course_id):
    return base_page(request)

def admin_course_section_create(request, course_id):
    return base_page(request)

def admin_course_section_assign_staff(request, course_id, section_id):
    return base_page(request)

def admin_course_office_hours(request, course_id):
    return base_page(request)

def admin_staff_office_hours(request, staff_id):
    return base_page(request)


# ======================
# Instructor
# ======================

def instructor_home(request):
    return base_page(request)

def instructor_office_hours(request, course_id):
    return base_page(request)

def instructor_office_hours_create(request, course_id):
    return base_page(request)

def instructor_office_hour_pending(request, course_id, hour_id):
    return base_page(request)

def instructor_office_hour_approve(request, course_id, hour_id):
    return base_page(request)

def instructor_student_list(request, course_id):
    return base_page(request)

def instructor_student_create(request, course_id):
    return base_page(request)

def instructor_student_edit(request, course_id, student_id):
    return base_page(request)

def instructor_report_tardy(request):
    return base_page(request)

def instructor_report_noshow(request):
    return base_page(request)

def instructor_report_create(request):
    return base_page(request)

def instructor_upcoming_reservations(request):
    return base_page(request)

#front-end decides what to return
def instructor_availability(request, instructor_id):
    return HttpResponse(f"Placeholder for instructor {instructor_id}")

# ======================
# TA
# ======================

def ta_home(request):
    return base_page(request)

def ta_office_hours(request):
    return base_page(request)

def ta_office_hours_propose(request):
    return base_page(request)

def ta_office_hours_for_course(request, course_id):
    return base_page(request)

def ta_upcoming_reservations(request):
    return base_page(request)

def ta_create_report(request):
    return base_page(request)


# ======================
# Student
# ======================

def student_home(request):
    return base_page(request)

def student_office_hour(request):
    return base_page(request)

def student_upcoming_reservation(request):
    return base_page(request)

#THESE TWO NEEDS TO BE WRITTEN BY SIMON (FRONT-END)
def create_reservation(request, office_hour_id):
    return HttpResponse(f"Create reservation placeholder for office_hour {office_hour_id}")

def cancel_reservation(request, reservation_id):
    return HttpResponse(f"Cancel reservation placeholder for reservation {reservation_id}")
