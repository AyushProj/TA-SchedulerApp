from django.urls import path
from SchedulerApp import views

urlpatterns = [
    # Main / Root
    path("", views.scheduler_home, name="scheduler_home"),
    path("scheduler/", views.scheduler_home, name="scheduler_home_2"),

    # ADMIN
    path("admin/", views.admin_home, name="admin_home"),

    # Staff
    path("admin/staff/", views.AdminStaffListView.as_view(), name="admin_staff_list"),
    path("admin/staff/create/", views.AdminStaffCreateView.as_view(), name="admin_staff_create"),
    path("admin/staff/<int:staff_id>/edit/", views.AdminStaffEditView.as_view(), name="admin_staff_edit"),
    path("admin/staff/<int:staff_id>/delete/", views.AdminStaffDeleteView.as_view(), name="admin_staff_delete"),

    # Courses
    path("admin/courses/", views.AdminCourseListView.as_view(), name="admin_course_list"),
    path("admin/courses/create/", views.AdminCourseCreateView.as_view(), name="admin_course_create"),
    path("admin/courses/<int:course_id>/delete/", views.AdminCourseDeleteView.as_view(), name="admin_course_delete"),

    # Sections & office hours placeholders (needed for URL existence)
    path(
        "admin/courses/<int:course_id>/sections/<int:section_id>/assign_staff/",
        views.AdminCourseSectionAssignStaffView.as_view(),
        name="admin_course_section_assign_staff"
    ),
    path(
        "admin/courses/<int:course_id>/office_hours/",
        views.AdminCourseOfficeHoursView.as_view(),
        name="admin_course_office_hours"
    ),
    path(
        "admin/staff/<int:staff_id>/office_hours/",
        views.AdminStaffOfficeHoursView.as_view(),
        name="admin_staff_office_hours"
    ),

    # INSTRUCTOR
    path("instructor/", views.InstructorHomeView.as_view(), name="instructor_home"),

    path(
        "instructor/courses/<int:course_id>/office_hours/",
        views.InstructorOfficeHoursView.as_view(),
        name="instructor_office_hours"
    ),
    path(
        "instructor/courses/<int:course_id>/office_hours/create/",
        views.InstructorOfficeHoursCreateView.as_view(),
        name="instructor_office_hours_create"
    ),
    path(
        "instructor/courses/<int:course_id>/office_hours/<int:hour_id>/pending/",
        views.InstructorOfficeHourPendingView.as_view(),
        name="instructor_office_hour_pending"
    ),
    path(
        "instructor/courses/<int:course_id>/office_hours/<int:hour_id>/approve/",
        views.InstructorOfficeHourApproveView.as_view(),
        name="instructor_office_hour_approve"
    ),

    path(
        "instructor/courses/<int:course_id>/students/",
        views.InstructorStudentListView.as_view(),
        name="instructor_student_list"
    ),
    path(
        "instructor/courses/<int:course_id>/students/create/",
        views.InstructorStudentCreateView.as_view(),
        name="instructor_student_create"
    ),
    path(
        "instructor/courses/<int:course_id>/students/<int:student_id>/edit/",
        views.InstructorStudentEditView.as_view(),
        name="instructor_student_edit"
    ),

    path("instructor/reports/tardy/", views.InstructorReportTardyView.as_view(), name="instructor_report_tardy"),
    path("instructor/reports/noshow/", views.InstructorReportNoShowView.as_view(), name="instructor_report_noshow"),
    path("instructor/reports/create/", views.InstructorReportCreateView.as_view(), name="instructor_report_create"),

    path("instructor/upcomming_reservations/", views.InstructorUpcomingReservationsView.as_view(),
         name="instructor_upcoming_reservations"),

    path(
        "scheduler/instructor/availability/<int:instructor_id>/",
        views.InstructorAvailabilityView.as_view(),
        name="instructor_availability"
    ),

    # TA

    path("ta/", views.TAHomeView.as_view(), name="ta_home"),
    path("ta/office_hours/", views.TAOfficeHoursView.as_view(), name="ta_office_hours"),
    path("ta/office_hours/propose/", views.TAProposeOfficeHoursView.as_view(), name="ta_office_hours_propose"),
    path("ta/office_hours/<int:course_id>/", views.TAOfficeHoursForCourseView.as_view(), name="ta_office_hours_for_course"),
    path("ta/upcomming_reservations/", views.TAUpcomingReservationsView.as_view(), name="ta_upcoming_reservations"),
    path("ta/create_report/", views.TARecordAttendanceView.as_view(), name="ta_record_attendance"),

    # STUDENT
    path("student/", views.StudentHomeView.as_view(), name="student_home"),
    path("student/office_hour/", views.StudentOfficeHourView.as_view(), name="student_office_hour"),
    path("student/upcoming_reservation/", views.StudentUpcomingReservationView.as_view(), name="student_upcoming_reservation"),

    # Reservation create + cancel
    path(
        "scheduler/reservation/create/<int:office_hour_id>/",
        views.CreateReservationView.as_view(),
        name="reservation_create"
    ),
    path(
        "scheduler/reservation/cancel/<int:reservation_id>/",
        views.CancelReservationView.as_view(),
        name="reservation_cancel"
    ),
]
