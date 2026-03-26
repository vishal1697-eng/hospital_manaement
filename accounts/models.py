from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('patient', 'Patient'),
        ('lab', 'Lab Staff'),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )

    is_approved = models.BooleanField(
        default=False
    )

    def __str__(self):
        return self.username
    
class DoctorProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    specialization = models.CharField(
        max_length=100
    )

    experience = models.IntegerField()

    qualification = models.CharField(
        max_length=200,
        blank=True,
        default="",
    )

    phone = models.CharField(
        max_length=15,
        blank=True,
        default="",
    )

    hospital_name = models.CharField(
        max_length=200,
        blank=True,
        default="",
    )

    is_approved = models.BooleanField(
        default=False
    )

    def __str__(self):
        return self.user.username
    
class PatientProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    age = models.IntegerField()

    gender = models.CharField(
        max_length=10
    )

    blood_group = models.CharField(
        max_length=5
    )

    phone = models.CharField(
        max_length=15
    )

    address = models.TextField()

    def __str__(self):
        return self.user.username
    
class LabStaffProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    lab_name = models.CharField(
        max_length=200
    )

    phone = models.CharField(
        max_length=15
    )

    def __str__(self):
        return self.user.username
