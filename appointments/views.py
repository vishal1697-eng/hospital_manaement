from datetime import time as dt_time

from django.db import IntegrityError, transaction
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import DoctorProfile, PatientProfile
from records.utils import log_activity
from .models import Appointment, AppointmentSlot


@login_required
def create_slot(request):

    if request.method == "POST":

        date = request.POST['date']
        start = request.POST['start']
        end = request.POST['end']

        try:
            doctor = DoctorProfile.objects.get(user=request.user)
        except DoctorProfile.DoesNotExist:
            return HttpResponseForbidden("Only doctors can create slots.")

        try:
            start_t = dt_time.fromisoformat(start)
            end_t = dt_time.fromisoformat(end)
        except ValueError:
            return HttpResponse("Invalid time format.")

        if end_t <= start_t:
            return HttpResponse("End time must be after start time.")

        try:
            AppointmentSlot.objects.create(
                doctor=doctor,
                date=date,
                start_time=start_t,
                end_time=end_t,
            )
        except IntegrityError:
            return HttpResponse("Slot already exists for that time.")

        return redirect('doctor_appointments')

    return render(request, 'create_slot.html')

@login_required
def available_slots(request):

    if getattr(request.user, "role", None) != "patient":
        return HttpResponseForbidden("Only patients can view available slots.")

    slots = AppointmentSlot.objects.filter(
        is_booked=False
    )

    return render(
        request,
        'available_slots.html',
        {'slots': slots}
    )

@login_required
def book_appointment(request, slot_id):

    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    try:
        patient = PatientProfile.objects.get(user=request.user)
    except PatientProfile.DoesNotExist:
        return HttpResponseForbidden("Only patients can book appointments.")

    with transaction.atomic():
        slot_qs = AppointmentSlot.objects.select_for_update().select_related(
            "doctor", "doctor__user"
        )
        slot = get_object_or_404(slot_qs, id=slot_id)

        if slot.is_booked:
            return HttpResponse("Slot already booked")

        try:
            appointment = Appointment.objects.create(
                patient=patient,
                doctor=slot.doctor,
                slot=slot,
                status='pending',
            )
        except IntegrityError:
            # Unique slot booking (OneToOne) prevents duplicates.
            return HttpResponse("Slot already booked")

        log_activity(
            request,
            "Booked Appointment",
            "Appointment",
            appointment.id,
        )

        slot.is_booked = True
        slot.save(update_fields=["is_booked"])

    return redirect('patient_appointments')


@login_required
def patient_appointments(request):

    if getattr(request.user, "role", None) != "patient":
        return HttpResponseForbidden("Patient access only.")

    try:
        patient = PatientProfile.objects.get(user=request.user)
    except PatientProfile.DoesNotExist:
        return HttpResponseForbidden("Patient access only.")

    appointments = (
        Appointment.objects.filter(patient=patient)
        .select_related("doctor", "doctor__user", "slot", "prescription")
        .order_by("-created_at")
    )

    return render(
        request,
        "patient_appointments.html",
        {"appointments": appointments},
    )


@login_required
def doctor_appointments(request):

    if getattr(request.user, "role", None) != "doctor":
        return HttpResponseForbidden("Doctor access only.")

    try:
        doctor = DoctorProfile.objects.get(user=request.user)
    except DoctorProfile.DoesNotExist:
        return HttpResponseForbidden("Doctor access only.")

    appointments = (
        Appointment.objects.filter(doctor=doctor)
        .select_related("patient", "patient__user", "slot", "prescription")
        .order_by("-created_at")
    )

    return render(
        request,
        "doctor_appointments.html",
        {"appointments": appointments, "status_choices": Appointment.STATUS_CHOICES},
    )


@login_required
def update_appointment_status(request, appointment_id):

    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    if getattr(request.user, "role", None) != "doctor":
        return HttpResponseForbidden("Doctor access only.")

    try:
        doctor = DoctorProfile.objects.get(user=request.user)
    except DoctorProfile.DoesNotExist:
        return HttpResponseForbidden("Doctor access only.")

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        doctor=doctor,
    )

    new_status = request.POST.get("status", "").strip()
    allowed = {choice[0] for choice in Appointment.STATUS_CHOICES}
    if new_status not in allowed:
        return HttpResponse("Invalid status.")

    appointment.status = new_status
    appointment.save(update_fields=["status"])

    return redirect("doctor_appointments")
