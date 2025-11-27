from django import forms
from .models import UserModel

class UserForm(forms.ModelForm):
    class Meta:
        model = UserModel
        fields = ['email', 'first_name', 'last_name', 'role', 'password']
        widgets = {
            'password': forms.PasswordInput(),
        }
