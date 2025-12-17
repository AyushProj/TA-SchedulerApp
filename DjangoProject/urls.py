from django.urls import path
from SchedulerApp import views

from django.shortcuts import redirect




urlpatterns = [
    # Main / Root
    # ALWAYS go to login when opening the site
    path("", views.SchedulerHomeView.as_view(), name="root_redirect"),



    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),


    # ADMIN

    path("admin/", views.AdminHomeView.as_view(), name="admin_home"),


    # Staff
    path("admin/staff/", views.AdminStaffListView.as_view(), name="admin_staff_list"),
    path("admin/staff/create/", views.AdminStaffCreateView.as_view(), name="admin_staff_create"),
    path("admin/staff/<int:staff_id>/edit/",views.AdminStaffEditView.as_view(),name="admin_staff_edit",),

    path("admin/staff/<int:staff_id>/delete/", views.AdminStaffDeleteView.as_view(), name="admin_staff_delete"),

    path("admin/office_hours/", views.AdminOfficeHoursView.as_view(), name="admin_office_hours"),
    # Courses
    path("admin/courses/", views.AdminCourseListView.as_view(), name="admin_course_list"),
    path("admin/courses/create/", views.AdminCourseCreateView.as_view(), name="admin_course_create"),
    path("admin/courses/<int:course_id>/delete/", views.AdminCourseDeleteView.as_view(), name="admin_course_delete"),

    path("admin/courses/<int:course_id>/edit/", views.AdminCourseEditView.as_view(), name="edit_course"),


    # Sections & office hours placeholders (needed for URL existence)
    path(
        "admin/courses/<int:course_id>/sections/assign_staff/",
        views.AdminCourseSectionAssignTaView.as_view(),
        name="admin_course_section_assign_ta",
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
path(
        "admin/courses/<int:course_id>/delete/",
        views.AdminCourseDeleteView.as_view(),
        name="delete_course",
    ),

    # INSTRUCTOR

# Instructor Home
    path("instructor/", views.InstructorHomeView.as_view(), name="instructor_home"),

    # Office Hours
    path("instructor/office-hours/cancel/", views.InstructorCancelOfficeHoursView.as_view(), name="instructor_cancel_office_hours"),

    path(
        "instructor/courses/office_hours/",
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

    # Students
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
        "instructor/courses/<int:course_id>/students/manage/",
        views.InstructorStudentManageView.as_view(),
        name="instructor_student_manage"
    ),
    path(
        "instructor/courses/<int:course_id>/students/upload/",
        views.InstructorStudentUploadView.as_view(),
        name="instructor_student_upload"
    ),
    path(
        "instructor/courses/<int:course_id>/students/<int:student_id>/edit/",
        views.InstructorStudentEditView.as_view(),
        name="instructor_student_edit"
    ),

    # Reports
    path(
        "instructor/reports/tardy/",
        views.InstructorReportTardyView.as_view(),
        name="instructor_report_tardy"
    ),
    path(
        "instructor/reports/noshow/",
        views.InstructorReportNoShowView.as_view(),
        name="instructor_report_noshow"
    ),
    path(
        "instructor/reports/create/",
        views.InstructorReportCreateView.as_view(),
        name="instructor_report_create"
    ),

    # Upcoming Reservations
    path(
        "instructor/pending/",
        views.InstructorPendingOfficeHoursView.as_view(),
        name="instructor_pending_office_hours"
    ),
    path(
        "instructor/office_hours/approve/<int:pk>/",
        views.InstructorOfficeHourApproveView.as_view(),
        name="instructor_approve_office_hour"
    ),
    path(
        "instructor/office_hours/deny/<int:pk>/",
        views.InstructorOfficeHourDenyView.as_view(),
        name="instructor_deny_office_hour"
    ),

    # Instructor Availability
    path(
        "instructor/availability/<int:instructor_id>/",
        views.InstructorAvailabilityView.as_view(),
        name="instructor_availability"
    ),


    # ta

    path("ta/", views.TAHomeView.as_view(), name="ta_home"),

    path("ta/office_hours/", views.TAOfficeHoursView.as_view(), name="ta_office_hours"),
    path("ta/office-hours/denied/clear/", views.TAClearDeniedOfficeHoursView.as_view(), name="ta_clear_denied_office_hours"),

    path("ta/office_hours/propose/", views.TAProposeOfficeHoursView.as_view(), name="ta_office_hours_propose"),
    path("ta/office_hours/<int:course_id>/", views.TAOfficeHoursForCourseView.as_view(), name="ta_office_hours_for_course"),
    path(
        "ta/upcoming_reservations/",
        views.TAUpcomingReservationsView.as_view(),
        name="ta_upcoming_reservations",
    ),
    path("ta/create_report/", views.TARecordAttendanceView.as_view(), name="ta_record_attendance"),

    # STUDENT
    path("student/", views.StudentHomeView.as_view(), name="student_home"),
    path("student/setup/", views.SetupView.as_view(), name="setup"),
    path("student/office_hours/", views.StudentOfficeHourView.as_view(), name="student_office_hours"),
    path(
        "student/reservations/",
        views.StudentUpcomingReservationView.as_view(),
        name="student_upcoming_reservation",
    ),
    path(
        "student/reservations/<int:reservation_id>/cancel/",
        views.CancelReservationView.as_view(),
        name="cancel_reservation",
    ),
    path("student/office_hours/reserve/<int:office_hour_id>/",
         views.CreateReservationView.as_view(),
         name="create_reservation"),
    # ReservationModel create + cancel
    path(
        "reservation/create/<int:office_hour_id>/",
        views.CreateReservationView.as_view(),
        name="reservation_create"
    ),
    path(
        "reservation/cancel/<int:reservation_id>/",
        views.CancelReservationView.as_view(),
        name="reservation_cancel"
    ),
]
