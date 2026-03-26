from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from records.utils import log_activity
from .models import DoctorProfile, LabStaffProfile, PatientProfile, User
from .forms import UserRegisterForm


def landing_page(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "landing.html")


@login_required
def admin_dashboard(request):
    if getattr(request.user, "role", None) != "admin":
        return HttpResponseForbidden("Admin access only.")

    pending_staff = (
        User.objects.filter(role__in=["doctor", "lab"], is_approved=False)
        .order_by("-date_joined")
        .only("username", "role", "email", "date_joined")[:10]
    )

    context = {
        "count_users": User.objects.count(),
        "count_pending_staff": User.objects.filter(role__in=["doctor", "lab"], is_approved=False).count(),
        "count_staff": User.objects.filter(role__in=["doctor", "lab"], is_approved=True).count(),
        "pending_staff": pending_staff,
    }

    return render(request, "dashboard_admin.html", context)


@login_required
def dashboard(request):
    role = getattr(request.user, "role", None)

    if role == "admin":
        return redirect("admin_dashboard")

    if role == "doctor":
        doctor = DoctorProfile.objects.filter(user=request.user).first()
        if not doctor:
            return redirect("complete_doctor_profile")

        from appointments.models import Appointment, AppointmentSlot
        from records.models import Prescription

        appts = Appointment.objects.filter(doctor=doctor).select_related(
            "patient", "patient__user", "slot"
        )
        slots = AppointmentSlot.objects.filter(doctor=doctor)
        prescriptions = Prescription.objects.filter(doctor=doctor)

        context = {
            "doctor": doctor,
            "count_pending": appts.filter(status="pending").count(),
            "count_confirmed": appts.filter(status="confirmed").count(),
            "count_completed": appts.filter(status="completed").count(),
            "count_slots": slots.count(),
            "count_prescriptions": prescriptions.count(),
            "recent_appointments": appts.order_by("-created_at")[:5],
        }
        return render(request, "dashboard_doctor.html", context)

    if role == "patient":
        patient = PatientProfile.objects.filter(user=request.user).first()
        if not patient:
            return redirect("complete_patient_profile")

        from appointments.models import Appointment
        from records.models import LabReport, Prescription

        appts = Appointment.objects.filter(patient=patient).select_related(
            "doctor", "doctor__user", "slot", "prescription"
        )
        prescriptions = Prescription.objects.filter(
            appointment__patient=patient, is_approved=True
        ).select_related("doctor", "doctor__user", "appointment", "appointment__slot")
        reports = LabReport.objects.filter(patient=patient, is_approved=True).select_related(
            "uploaded_by", "uploaded_by__user"
        )

        context = {
            "patient": patient,
            "count_upcoming": appts.filter(status__in=["pending", "confirmed"]).count(),
            "count_completed": appts.filter(status="completed").count(),
            "count_prescriptions": prescriptions.count(),
            "count_reports": reports.count(),
            "recent_appointments": appts.order_by("-created_at")[:5],
        }
        return render(request, "dashboard_patient.html", context)

    if role == "lab":
        lab_staff = LabStaffProfile.objects.filter(user=request.user).first()
        if not lab_staff:
            return redirect("complete_lab_profile")

        from records.models import LabReport

        reports = LabReport.objects.filter(uploaded_by=lab_staff).select_related(
            "patient", "patient__user"
        )

        context = {
            "lab_staff": lab_staff,
            "count_uploaded": reports.count(),
            "count_approved": reports.filter(is_approved=True).count(),
            "count_pending": reports.filter(is_approved=False).count(),
            "recent_reports": reports.order_by("-created_at")[:6],
        }
        return render(request, "dashboard_lab.html", context)

    return redirect("login")


def register_view(request):

    form = UserRegisterForm()

    if request.method == "POST":

        form = UserRegisterForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            # Patient auto approval (admin can approve other roles later).
            if user.role == "patient":
                user.is_approved = True

            # If someone registers as "admin", ensure they can access Django admin.
            # Note: for real deployments, avoid letting users self-register as admin.
            if user.role == "admin":
                user.is_approved = True
                user.is_staff = True
                user.is_superuser = True

            user.save()

            if user.role in {"doctor", "lab"}:
                messages.info(
                    request,
                    "Account created. Please wait for admin approval before logging in.",
                )
            elif user.role == "admin":
                messages.success(request, "Admin account created. Redirecting to admin dashboard.")
            else:
                messages.success(request, "Account created. You can login now.")

            return redirect('login')

    return render(request, 'register.html', {'form': form})

def login_view(request):

    if request.method == "POST":

        username = request.POST['username']
        password = request.POST['password']

        if not username or not password:
            return render(
                request,
                "login.html",
                {"error": "Please enter both username and password."},
            )

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            # Block unapproved staff-like roles.
            if user.role in {"doctor", "lab"} and not user.is_approved:
                return render(
                    request,
                    "login.html",
                    {"error": "Your account is pending admin approval."},
                )

            login(request, user)

            log_activity(
                request,
                "User Login",
                "User",
                user.id,
            )

            if user.role == "doctor":
                if not DoctorProfile.objects.filter(user=user).exists():
                    return redirect("complete_doctor_profile")
                return redirect("dashboard")

            elif user.role == "patient":
                if not PatientProfile.objects.filter(user=user).exists():
                    return redirect("complete_patient_profile")
                return redirect("dashboard")

            elif user.role == "admin":
                if not user.is_staff or not user.is_superuser:
                    user.is_staff = True
                    user.is_superuser = True
                    user.save(update_fields=["is_staff", "is_superuser"])
                return redirect("admin_dashboard")

            elif user.role == "lab":
                if not LabStaffProfile.objects.filter(user=user).exists():
                    return redirect("complete_lab_profile")
                return redirect("dashboard")

        return render(
            request,
            "login.html",
            {"error": "Invalid username or password."},
        )

    return render(request, 'login.html')


def logout_view(request):

    logout(request)

    return redirect('login')


@login_required
def complete_doctor_profile(request):

    if getattr(request.user, "role", None) != "doctor":
        return HttpResponseForbidden("Doctor access only.")

    if DoctorProfile.objects.filter(user=request.user).exists():
        return redirect("dashboard")

    if request.method == "POST":
        specialization = request.POST.get("specialization", "").strip()
        experience = request.POST.get("experience", "").strip()
        qualification = request.POST.get("qualification", "").strip()
        phone = request.POST.get("phone", "").strip()
        hospital_name = request.POST.get("hospital_name", "").strip()

        if not all([specialization, experience, qualification, phone, hospital_name]):
            return render(
                request,
                "complete_doctor_profile.html",
                {"error": "Please fill all fields."},
            )

        try:
            experience_i = int(experience)
        except ValueError:
            return render(
                request,
                "complete_doctor_profile.html",
                {"error": "Experience must be a number."},
            )

        DoctorProfile.objects.create(
            user=request.user,
            specialization=specialization,
            experience=experience_i,
            qualification=qualification,
            phone=phone,
            hospital_name=hospital_name,
        )

        log_activity(request, "Completed Doctor Profile", "DoctorProfile")
        return redirect("dashboard")

    return render(request, "complete_doctor_profile.html")


@login_required
def complete_patient_profile(request):

    if getattr(request.user, "role", None) != "patient":
        return HttpResponseForbidden("Patient access only.")

    if PatientProfile.objects.filter(user=request.user).exists():
        return redirect("dashboard")

    if request.method == "POST":
        age = request.POST.get("age", "").strip()
        gender = request.POST.get("gender", "").strip()
        blood_group = request.POST.get("blood_group", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()

        if not all([age, gender, blood_group, phone, address]):
            return render(
                request,
                "complete_patient_profile.html",
                {"error": "Please fill all fields."},
            )

        try:
            age_i = int(age)
        except ValueError:
            return render(
                request,
                "complete_patient_profile.html",
                {"error": "Age must be a number."},
            )

        PatientProfile.objects.create(
            user=request.user,
            age=age_i,
            gender=gender,
            blood_group=blood_group,
            phone=phone,
            address=address,
        )

        log_activity(request, "Completed Patient Profile", "PatientProfile")
        return redirect("dashboard")

    return render(request, "complete_patient_profile.html")


@login_required
def complete_lab_profile(request):

    if getattr(request.user, "role", None) != "lab":
        return HttpResponseForbidden("Lab staff access only.")

    if LabStaffProfile.objects.filter(user=request.user).exists():
        return redirect("dashboard")

    if request.method == "POST":
        lab_name = request.POST.get("lab_name", "").strip()
        phone = request.POST.get("phone", "").strip()

        if not all([lab_name, phone]):
            return render(
                request,
                "complete_lab_profile.html",
                {"error": "Please fill all fields."},
            )

        LabStaffProfile.objects.create(
            user=request.user,
            lab_name=lab_name,
            phone=phone,
        )

        log_activity(request, "Completed Lab Profile", "LabStaffProfile")
        return redirect("dashboard")

    return render(request, "complete_lab_profile.html")
