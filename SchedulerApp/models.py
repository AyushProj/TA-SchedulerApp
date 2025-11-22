from multiprocessing.util import MAXFD

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

# Create your models here.

#model for the Office Hour class
class OfficeHourModel(models.Model):
    # Since IDs are integers in the low level design, validators ensures 5 digits
    office_hour_id = models.AutoField(primary_key=True)
    staff_id = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(99999)])
    course_id = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(99999)])
    day_of_week = models.CharField(default="M", max_length=1)
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.TextField(default='TBD')
    status = models.CharField(max_length=10, default='PENDING')

#model for the Course class
class CourseModel(models.Model):
    code = models.IntegerField()
    name = models.CharField(max_length=255)
    section = models.CharField(max_length=10)
    instructorId = models.IntegerField()

    def __str__(self):
        return f"{self.code} - {self.name} ({self.section})"
