from django.urls import path
from SchedulerApp import views

urlpatterns = [
    path("", views.scheduler_home),
    # Main
    path("scheduler/", views.scheduler_home),

    # Admin
    path("admin/", views.admin_home),
    path("admin/staff/", views.admin_staff_list),
    path("admin/staff/create/", views.admin_staff_create),
    path("admin/staff/<int:staff_id>/edit/", views.admin_staff_edit),
    path("admin/staff/<int:staff_id>/delete/", views.admin_staff_delete),

    path("admin/courses/", views.admin_course_list),
    path("admin/courses/create/", views.admin_course_create),
    path("admin/courses/<int:course_id>/edit/", views.admin_course_edit),
    path("admin/courses/<int:course_id>/delete/", views.admin_course_delete),

    path("admin/courses/<int:course_id>/sections/", views.admin_course_section_list),
    path("admin/courses/<int:course_id>/sections/create/", views.admin_course_section_create),
    path("admin/courses/<int:course_id>/sections/<int:section_id>/assign_staff/",
         views.admin_course_section_assign_staff),

    path("admin/courses/<int:course_id>/office_hours/", views.admin_course_office_hours),
    path("admin/staff/<int:staff_id>/office_hours/", views.admin_staff_office_hours),

    # Instructor
    path("instructor/", views.instructor_home),
    path("instructor/courses/<int:course_id>/office_hours/", views.instructor_office_hours),
    path("instructor/courses/<int:course_id>/office_hours/create/", views.instructor_office_hours_create),
    path("instructor/courses/<int:course_id>/office_hours/<int:hour_id>/pending/",
         views.instructor_office_hour_pending),
    path("instructor/courses/<int:course_id>/office_hours/<int:hour_id>/approve/",
         views.instructor_office_hour_approve),

    path("instructor/courses/<int:course_id>/students/", views.instructor_student_list),
    path("instructor/courses/<int:course_id>/students/create/", views.instructor_student_create),
    path("instructor/courses/<int:course_id>/students/<int:student_id>/edit/",
         views.instructor_student_edit),

    path("instructor/reports/tardy/", views.instructor_report_tardy),
    path("instructor/reports/noshow/", views.instructor_report_noshow),
    path("instructor/reports/create/", views.instructor_report_create),

    path("instructor/upcomming_reservations/", views.instructor_upcoming_reservations),
path("scheduler/instructor/availability/<int:instructor_id>/", views.instructor_availability),
    # TA
    path("ta/", views.ta_home),
    path("ta/office_hours/", views.ta_office_hours),
    path("ta/office_hours/propose/", views.ta_office_hours_propose),
    path("ta/office_hours/<int:course_id>/", views.ta_office_hours_for_course),
    path("ta/upcomming_reservations/", views.ta_upcoming_reservations),
    path("ta/create_report/", views.ta_create_report),

    # Student
    path("student/", views.student_home),
    path("student/office_hour/", views.student_office_hour),
    path("student/upcoming_reservation/", views.student_upcoming_reservation),
    path("scheduler/reservation/create/<int:office_hour_id>/", views.create_reservation),
    path("scheduler/reservation/cancel/<int:reservation_id>/", views.cancel_reservation),

]
