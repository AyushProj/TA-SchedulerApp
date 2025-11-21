from django.db import models

#created this so in the future we can just replace this instead of touching
#the user model itself
class UserRole(models.TextChoices):
    ADMIN = "Admin"
    INSTRUCTOR = "Instructor"
    TA = "TA"
    STUDENT = "Student"

class User(models.Model):
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.STUDENT
    )

    created_at = models.DateTimeField(auto_now_add=True)
    #formatting
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"
