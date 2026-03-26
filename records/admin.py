from django.contrib import admin
from .models import AuditLog, LabReport, Prescription


@admin.action(description="Approve selected prescriptions")
def approve_prescriptions(modeladmin, request, queryset):
    queryset.update(is_approved=True)


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):

    list_display = ("id", "appointment", "doctor", "is_approved", "created_at")
    list_filter = ("is_approved", "doctor")
    search_fields = ("appointment__id", "doctor__user__username")
    actions = (approve_prescriptions,)


@admin.action(description="Approve selected lab reports")
def approve_lab_reports(modeladmin, request, queryset):
    queryset.update(is_approved=True)


@admin.register(LabReport)
class LabReportAdmin(admin.ModelAdmin):

    list_display = ("id", "patient", "uploaded_by", "report_type", "is_approved", "created_at")
    list_filter = ("is_approved", "report_type", "uploaded_by")
    search_fields = ("patient__user__username", "uploaded_by__user__username", "report_type")
    actions = (approve_lab_reports,)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "action",
        "model_name",
        "record_id",
        "timestamp",
        "ip_address",
    )
    list_filter = ("action", "model_name")
    search_fields = ("user__username", "action")
