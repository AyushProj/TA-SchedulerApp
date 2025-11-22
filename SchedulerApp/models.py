from multiprocessing.util import MAXFD

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

# Create your models here.

class OfficeHour(models.Model):
    # Since IDs are integers in the low level design, validators ensures 5 digits
    staff_id = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(99999)])
    course_id = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(99999)])
    day_of_week = models.CharField(max_length=1, default='M')
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.TextField(default='TBD')