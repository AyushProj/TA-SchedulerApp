from multiprocessing.util import MAXFD

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

# Create your models here.

#model for the Office Hour class
class OfficeHour(models.Model):
    # Since IDs are integers in the low level design, validators ensures 5 digits
    staff_id = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(99999)])
    course_id = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(99999)])
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    location = models.TextField(default='TBD')
    
#model for the Course class
class CourseModel(models.Model):
    code = models.IntegerField()
    name = models.CharField(max_length=255)
    section = models.CharField(max_length=10)
    instructorId = models.IntegerField()

    def __str__(self):
        return f"{self.code} - {self.name} ({self.section})"
