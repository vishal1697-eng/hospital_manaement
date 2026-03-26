from django.db import models

from accounts.models import DoctorProfile, PatientProfile


class AppointmentSlot(models.Model):

    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE
    )

    date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField()

    is_booked = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "date", "start_time", "end_time"],
                name="unique_slot_per_doctor_time",
            )
        ]

    def __str__(self):
        return f"{self.doctor.user.username} - {self.date} {self.start_time}"


class Appointment(models.Model):

    STATUS_CHOICES = (
        ('pending','Pending'),
        ('confirmed','Confirmed'),
        ('completed','Completed'),
        ('cancelled','Cancelled')
    )

    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE
    )

    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE
    )

    slot = models.OneToOneField(
        AppointmentSlot,
        on_delete=models.CASCADE
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.patient.user.username} - {self.doctor.user.username}"
