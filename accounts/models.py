from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.


COUNTRY_CHOICES = [
    ('India', 'India'),
    ('USA', 'USA'),
    ('UK', 'UK'),
]

STATE_CHOICES = [
    ('Kerala', 'Kerala'),
    ('Tamil Nadu', 'Tamil Nadu'),
    ('Maharashtra', 'Maharashtra'),
]

DISTRICT_CHOICES = [
    ('Ernakulam', 'Ernakulam'),
    ('Thiruvananthapuram', 'Thiruvananthapuram'),
    ('Kollam', 'Kollam'),
    ('Kannur', 'Kannur'),
]


class Users(AbstractUser):
    ROLE_CHOICES=(
        ('student','Student'),
        ('trainer','Trainer'),
        ('manager','Manager'),
    )

    role=models.CharField(max_length=50,choices=ROLE_CHOICES)
    country = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    district = models.CharField(max_length=100, null=True, blank=True)
    whatsapp = models.CharField(max_length=20, blank=True, null=True)
    skype = models.CharField(max_length=100, blank=True, null=True)
