from django.urls import path
from . import views

urlpatterns = [

    path(
        'upload/<int:appointment_id>/',
        views.upload_prescription,
        name='upload_prescription'
    ),

    path('my/', views.my_prescriptions, name='my_prescriptions'),

    path('doctor/', views.doctor_prescriptions, name='doctor_prescriptions'),

    path('lab/upload/', views.upload_lab_report, name='upload_lab_report'),

    path('lab/reports/', views.patient_reports, name='patient_reports'),

    # Convenience alias (no URL name, to avoid duplicates)
    path('upload-report/', views.upload_lab_report),

    path('medical-history/', views.medical_history, name='medical_history'),

]
