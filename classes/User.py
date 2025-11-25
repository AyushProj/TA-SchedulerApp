from SchedulerApp.models import UserModel
from django.core.exceptions import ObjectDoesNotExist
class User:
    def __init__(self, email, first_name=None, last_name=None):
        self.email = email
        self.first_name = first_name
        self.last_name = last_name

    @staticmethod
    def login(email, password):
        pass

    @staticmethod
    def logout(self): #not sure about this thing
        pass

    @staticmethod
    def get_first_name(email):
        try:
            user = UserModel.objects.get(id=email)
            return user.first_name

        except ObjectDoesNotExist:
            return False

    @staticmethod
    def get_last_name(email):
        try:
            user = UserModel.objects.get(id=email)
            return user.last_name

        except ObjectDoesNotExist:
            return False