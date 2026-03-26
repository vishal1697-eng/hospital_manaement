from django.contrib import admin

from .models import DoctorProfile, LabStaffProfile, PatientProfile, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        "username",
        "email",
        "role",
        "is_approved",
        "is_staff",
        "is_superuser",
        "is_active",
        "date_joined",
    )
    list_filter = ("role", "is_approved", "is_staff", "is_superuser", "is_active")
    search_fields = ("username", "email")
    ordering = ("-date_joined",)


@admin.register(DoctorProfile)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("user", "specialization", "experience", "is_approved")
    list_filter = ("is_approved",)


admin.site.register(PatientProfile)


@admin.register(LabStaffProfile)
class LabStaffAdmin(admin.ModelAdmin):
    list_display = ("user", "lab_name", "phone")
    search_fields = ("user__username", "lab_name", "phone")
