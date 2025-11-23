from django import forms
from .models import User

class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'role', 'password']
        widgets = {
            'password': forms.PasswordInput(),
        }
