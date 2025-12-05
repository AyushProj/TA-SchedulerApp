from datetime import datetime, timedelta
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
    @staticmethod
    def create_reservation(
            office_hour_id,
            student_id,
            start_time,
            end_time=None,
            status="Reserved",
            duration_blocks=None,
    ):
        """
        Creates a ReservationModel row in the database.

        - If `end_time` is omitted and `duration_blocks` is provided,
          end_time = start_time + duration_blocks * 15 minutes.
        - If both `end_time` and `duration_blocks` are omitted,
          default is 1 hour.

        Returns
        -------
        int
            New reservation_id (primary key).
        """
        # Validation
        if not isinstance(office_hour_id, int) or office_hour_id <= 0:
            raise ValueError("Invalid office_hour_id")

        if not isinstance(student_id, int) or student_id <= 0:
            raise ValueError("Invalid student_id")

        if not isinstance(start_time, datetime):
            raise ValueError("start_time must be a datetime")

        if end_time is not None and not isinstance(end_time, datetime):
            raise ValueError("end_time must be a datetime when provided")

        # If duration_blocks is provided and no explicit end_time, derive it.
        if duration_blocks is not None and end_time is None:
            if not isinstance(duration_blocks, int):
                raise ValueError("duration_blocks must be an int")
            if duration_blocks <= 0:
                raise ValueError("duration_blocks must be positive")
            # each block = 15 minutes
            end_time = start_time + timedelta(minutes=15 * duration_blocks)

        # If we still don't have an end_time, default to 1 hour after start.
        if end_time is None:
            end_time = start_time + timedelta(hours=1)

        # Fetch real FK objects
        office_hour = OfficeHourModel.objects.get(pk=office_hour_id)
        student = UserModel.objects.get(pk=student_id)

        # Normalize status capitalization ("Reserved", "Canceled", etc.)
        if isinstance(status, str):
            normalized_status = status.capitalize()
        else:
            normalized_status = status

        # Create reservation
        new_res = ReservationModel.objects.create(
            office_hour=office_hour,
            student=student,
            start_time=start_time,
            end_time=end_time,
            status=normalized_status,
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
