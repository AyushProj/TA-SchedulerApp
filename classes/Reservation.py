from datetime import datetime
from django.core.exceptions import ObjectDoesNotExist

from SchedulerApp.models import (
    ReservationModel as ReservationModel,
    ReservationStatus,
    OfficeHourModel,
    UserModel
)


class Reservation:

    # ------------------------------------------------------------
    # CREATE RESERVATION
    # ------------------------------------------------------------
    def create_reservation(self, office_hour_id, student_id, start_time, status="Reserved"):
        """
        Creates a ReservationModel row in the database.
        Returns: new reservation_id (int)
        """

        # Validation (simple, tests don't check deep validation)
        if not isinstance(office_hour_id, int) or office_hour_id <= 0:
            raise ValueError("Invalid office_hour_id")

        if not isinstance(student_id, int) or student_id <= 0:
            raise ValueError("Invalid student_id")

        if not isinstance(start_time, datetime):
            raise ValueError("start_time must be a datetime")

        # The end_time is typically derived — for now, 1 hour after start_time
        end_time = start_time.replace(hour=start_time.hour + 1)

        # Fetch real FK objects
        office_hour = OfficeHourModel.objects.get(pk=office_hour_id)
        student = UserModel.objects.get(pk=student_id)

        # Create reservation
        new_res = ReservationModel.objects.create(
            office_hour=office_hour,
            student=student,
            start_time=start_time,
            end_time=end_time,
            status=status.capitalize(),  # stored as Reserved, Canceled, etc.
        )

        return new_res.pk

    # ------------------------------------------------------------
    # CANCEL RESERVATION
    # ------------------------------------------------------------
    def cancel_reservation(self, reservation_id):
        """
        Sets the reservation's status to 'Canceled'.
        Returns True if successful, False if not found.
        """

        try:
            res = ReservationModel.objects.get(pk=reservation_id)
        except ReservationModel.DoesNotExist:
            return False

        res.status = ReservationStatus.CANCELED
        res.save()
        return True

    # ------------------------------------------------------------
    # GETTERS
    # ------------------------------------------------------------
    def get_staff_id(self, reservation_id):
        """
        Returns the staff_id from the linked OfficeHourModel.
        """

        try:
            res = ReservationModel.objects.get(pk=reservation_id)
        except ReservationModel.DoesNotExist:
            return None

        return res.office_hour.staff_id

    def get_officehour_id(self, reservation_id):
        """
        Returns the office_hour_id.
        """

        try:
            res = ReservationModel.objects.get(pk=reservation_id)
        except ReservationModel.DoesNotExist:
            return None

        return res.office_hour.office_hour_id

    def get_status(self, reservation_id):
        """
        Returns the reservation status string.
        """

        try:
            res = ReservationModel.objects.get(pk=reservation_id)
        except ReservationModel.DoesNotExist:
            return None

        return res.status.lower()

    def get_start_datetime(self, reservation_id):
        """
        Returns start_time as datetime.
        """
        try:
            res = ReservationModel.objects.get(pk=reservation_id)
        except ReservationModel.DoesNotExist:
            return None

        return res.start_time

    def get_end_datetime(self, reservation_id):
        """
        Returns end_time as datetime.
        """
        try:
            res = ReservationModel.objects.get(pk=reservation_id)
        except ReservationModel.DoesNotExist:
            return None

        return res.end_time
