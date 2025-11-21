from django.db import models

# Create your models here.

#model for the Course class
class CourseModel(models.Model):
    code = models.IntegerField()
    name = models.CharField(max_length=255)
    section = models.CharField(max_length=10)
    instructorId = models.IntegerField()

    def __str__(self):
        return f"{self.code} - {self.name} ({self.section})"