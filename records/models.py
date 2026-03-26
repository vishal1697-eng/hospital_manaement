from django.db import models
from django.conf import settings

from accounts.models import DoctorProfile, LabStaffProfile, PatientProfile
from appointments.models import Appointment


class Prescription(models.Model):

    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name="prescription",
    )

    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE
    )

    file = models.FileField(
        upload_to="prescriptions/"
    )

    notes = models.TextField()

    is_approved = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Prescription - {self.appointment}"


class LabReport(models.Model):

    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE
    )

    report_file = models.FileField(
        upload_to="lab_reports/"
    )

    uploaded_by = models.ForeignKey(
        LabStaffProfile,
        on_delete=models.CASCADE
    )

    report_type = models.CharField(
        max_length=200
    )

    notes = models.TextField(
        blank=True,
        null=True
    )

    is_approved = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Report - {self.patient.user.username}"

class AuditLog(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )

    action = models.CharField(
        max_length=255
    )

    model_name = models.CharField(
        max_length=100
    )

    record_id = models.IntegerField(
        null=True,
        blank=True
    )

    timestamp = models.DateTimeField(
        auto_now_add=True
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.user} - {self.action}"
