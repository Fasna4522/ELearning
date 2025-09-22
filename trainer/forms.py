
from django.contrib.auth import get_user_model
from accounts.models import Users
from student.models import Course

User = get_user_model()
from django import forms


class TrainerContactForm(forms.ModelForm):
    class Meta:
        model = Users
        fields = ['whatsapp', 'skype']
        widgets = {
            'whatsapp': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your WhatsApp number'
            }),
            'skype': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your Skype ID'
            }),
        }
        labels = {
            'whatsapp': 'WhatsApp',
            'skype': 'Skype',
        }


class EnrollStudentForm(forms.Form):
    student = forms.ModelChoiceField(
        queryset=User.objects.filter(role='student'),
        widget=forms.Select(attrs={
            'class': 'form-select form-select-lg rounded-3'
        })
    )
    course = forms.ModelChoiceField(
        queryset=Course.objects.none(),
        widget=forms.Select(attrs={
            'class': 'form-select form-select-lg rounded-3'
        })
    )

    def __init__(self, *args, **kwargs):
        trainer = kwargs.pop('trainer', None)
        super(EnrollStudentForm, self).__init__(*args, **kwargs)

        if trainer:
            self.fields['course'].queryset = Course.objects.filter(trainer=trainer)

