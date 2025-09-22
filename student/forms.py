from django import forms

from accounts.models import Users
from .models import VideoRating, TrainerRating, Enrollment, Course


class VideoRatingForm(forms.ModelForm):
    class Meta:
        model = VideoRating
        fields = ['rating']
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5})
        }

class TrainerRatingForm(forms.ModelForm):
    class Meta:
        model = TrainerRating
        fields = ['rating']
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5})
        }

class UpdatePaymentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['student', 'course', 'is_paid']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only unpaid enrollments
        self.fields['student'].queryset = Users.objects.filter(role='student')
        self.fields['course'].queryset = Course.objects.filter(
            enrollment__is_paid=False
        ).distinct()
