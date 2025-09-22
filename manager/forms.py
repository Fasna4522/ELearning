from django import forms
from student.models import Enrollment, Trainer, Course
from django.contrib.auth import get_user_model

User = get_user_model()

class UpdatePaymentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['student', 'course', 'is_paid']


class TrainerForm(forms.ModelForm):
    class Meta:
        model = Trainer
        fields = ['user', 'bio', 'skype_id', 'whatsapp_number']
        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 1,
                'style': 'resize: none;',
                'class': 'form-control'
            }),
            'skype_id': forms.TextInput(attrs={'class': 'form-control'}),
            'whatsapp_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(TrainerForm, self).__init__(*args, **kwargs)
        self.fields['user'].queryset = User.objects.filter(role='trainer')
        self.fields['user'].widget.attrs.update({'class': 'form-control'})

class TrainerAssignmentForm(forms.Form):
    course = forms.ModelChoiceField(queryset=Course.objects.all())
    trainer = forms.ModelChoiceField(queryset=Trainer.objects.all())