from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import DoctorProfile, LabStaffProfile, PatientProfile
from appointments.models import Appointment
from .models import LabReport, Prescription
from .utils import log_activity


@login_required
def upload_prescription(request, appointment_id):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    if getattr(request.user, "role", None) != "doctor":
        return HttpResponseForbidden("Only doctors can upload prescriptions.")

    try:
        doctor = DoctorProfile.objects.get(user=request.user)
    except DoctorProfile.DoesNotExist:
        return HttpResponseForbidden("Only doctors can upload prescriptions.")

    if appointment.doctor_id != doctor.id:
        return HttpResponseForbidden("You cannot upload a prescription for this appointment.")

    existing = Prescription.objects.filter(appointment=appointment).first()

    if request.method == "POST":

        if existing is not None:
            return HttpResponse("Prescription already uploaded for this appointment.")

        uploaded_file = request.FILES.get("file")
        if not uploaded_file:
            return render(
                request,
                "upload_prescription.html",
                {"appointment": appointment, "error": "Please select a file to upload."},
            )

        notes = request.POST.get("notes", "")

        prescription = Prescription.objects.create(
            appointment=appointment,
            doctor=doctor,
            file=uploaded_file,
            notes=notes,
        )

        log_activity(
            request,
            "Uploaded Prescription",
            "Prescription",
            prescription.id,
        )

        return redirect('doctor_appointments')

    if request.method != "GET":
        return HttpResponseNotAllowed(["GET", "POST"])

    return render(
        request,
        'upload_prescription.html',
        {'appointment': appointment, "existing": existing}
    )


@login_required
def my_prescriptions(request):

    if getattr(request.user, "role", None) != "patient":
        return HttpResponseForbidden("Patient access only.")

    try:
        patient = PatientProfile.objects.get(user=request.user)
    except PatientProfile.DoesNotExist:
        return HttpResponseForbidden("Patient access only.")

    prescriptions = (
        Prescription.objects.filter(appointment__patient=patient, is_approved=True)
        .select_related("doctor", "doctor__user", "appointment", "appointment__slot")
        .order_by("-created_at")
    )

    return render(
        request,
        "my_prescriptions.html",
        {"prescriptions": prescriptions},
    )


@login_required
def doctor_prescriptions(request):

    if getattr(request.user, "role", None) != "doctor":
        return HttpResponseForbidden("Doctor access only.")

    try:
        doctor = DoctorProfile.objects.get(user=request.user)
    except DoctorProfile.DoesNotExist:
        return HttpResponseForbidden("Doctor access only.")

    prescriptions = (
        Prescription.objects.filter(doctor=doctor)
        .select_related("appointment", "appointment__patient", "appointment__patient__user", "appointment__slot")
        .order_by("-created_at")
    )

    return render(
        request,
        "doctor_prescriptions.html",
        {"prescriptions": prescriptions},
    )

@login_required
def upload_lab_report(request):

    if getattr(request.user, "role", None) != "lab":
        return HttpResponseForbidden("Lab staff access only.")

    try:
        lab_staff = LabStaffProfile.objects.get(user=request.user)
    except LabStaffProfile.DoesNotExist:
        return HttpResponseForbidden("Lab staff access only.")

    patients = PatientProfile.objects.all()

    if request.method == "POST":

        patient_id = request.POST.get("patient")
        report_file = request.FILES.get("file")
        report_type = request.POST.get("type", "").strip()
        notes = request.POST.get("notes", "")

        if not patient_id:
            return render(
                request,
                "upload_lab_report.html",
                {"patients": patients, "error": "Please select a patient."},
            )

        if not report_file:
            return render(
                request,
                "upload_lab_report.html",
                {"patients": patients, "error": "Please select a report file."},
            )

        if not report_type:
            return render(
                request,
                "upload_lab_report.html",
                {"patients": patients, "error": "Please enter a report type."},
            )

        patient = PatientProfile.objects.get(id=patient_id)

        report = LabReport.objects.create(

            patient=patient,
            report_file=report_file,
            uploaded_by=lab_staff,
            report_type=report_type,
            notes=notes

        )

        log_activity(
            request,
            "Uploaded Lab Report",
            "LabReport",
            report.id,
        )

        return redirect('upload_lab_report')

    if request.method != "GET":
        return HttpResponseNotAllowed(["GET", "POST"])

    return render(
        request,
        'upload_lab_report.html',
        {'patients': patients}
    )


@login_required
def patient_reports(request):

    if getattr(request.user, "role", None) != "patient":
        return HttpResponseForbidden("Patient access only.")

    try:
        patient = PatientProfile.objects.get(user=request.user)
    except PatientProfile.DoesNotExist:
        return HttpResponseForbidden("Patient access only.")

    reports = (
        LabReport.objects.filter(patient=patient, is_approved=True)
        .select_related("uploaded_by", "uploaded_by__user")
        .order_by("-created_at")
    )

    return render(
        request,
        "patient_reports.html",
        {"reports": reports},
    )


@login_required
def medical_history(request):

    if getattr(request.user, "role", None) != "patient":
        return HttpResponseForbidden("Patient access only.")

    try:
        patient = PatientProfile.objects.get(user=request.user)
    except PatientProfile.DoesNotExist:
        return HttpResponseForbidden("Patient access only.")

    appointments = (
        Appointment.objects.filter(patient=patient)
        .select_related("doctor", "doctor__user", "slot")
        .order_by("-slot__date", "-slot__start_time")
    )

    prescriptions = (
        Prescription.objects.filter(appointment__patient=patient, is_approved=True)
        .select_related("doctor", "doctor__user", "appointment", "appointment__slot")
        .order_by("-created_at")
    )

    lab_reports = (
        LabReport.objects.filter(patient=patient, is_approved=True)
        .select_related("uploaded_by", "uploaded_by__user")
        .order_by("-created_at")
    )

    return render(
        request,
        "medical_history.html",
        {
            "appointments": appointments,
            "prescriptions": prescriptions,
            "lab_reports": lab_reports,
        },
    )
