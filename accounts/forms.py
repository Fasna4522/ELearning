from django import forms
from django.contrib.auth.forms import UserCreationForm
from accounts.models import Users, COUNTRY_CHOICES, STATE_CHOICES, DISTRICT_CHOICES


class RegisterForm(UserCreationForm):
    email= forms.EmailField(required=True)
    role= forms.ChoiceField(choices=Users.ROLE_CHOICES)
    country=forms.ChoiceField(choices=COUNTRY_CHOICES)
    state = forms.ChoiceField(choices=STATE_CHOICES)
    district = forms.ChoiceField(choices=DISTRICT_CHOICES)

    class Meta:
        model= Users
        fields= ['username','email','password1','password2','role']