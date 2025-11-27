from SchedulerApp.models import UserModel, UserRole
from django.core.exceptions import ObjectDoesNotExist


class User:

    def __init__(self, email, first_name=None, last_name=None):
        self.email = email
        self.first_name = first_name
        self.last_name = last_name

    def login(self, email, password):
        try:
            user = UserModel.objects.get(email=email)
            return user.password == password
        except ObjectDoesNotExist:
            return False

    def logout(self):
        return True

    def get_name(self, user_id):
        try:
            user = UserModel.objects.get(pk=user_id)
            return f"{user.first_name} {user.last_name}"
        except ObjectDoesNotExist:
            return ""

    def get_role(self, user_id):
        try:
            user = UserModel.objects.get(pk=user_id)
            return user.role
        except ObjectDoesNotExist:
            return "student"