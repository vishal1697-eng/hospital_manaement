from django.urls import path
from . import views

urlpatterns = [

    path('', views.available_slots, name='appointments_home'),

    path('create-slot/', views.create_slot, name='create_slot'),
    path('available-slots/', views.available_slots, name='available_slots'),
    
    path(
        'book/<int:slot_id>/',
        views.book_appointment,
        name='book_appointment'
    ),
    path('my-appointments/', views.patient_appointments, name='patient_appointments'),
    path('doctor-appointments/', views.doctor_appointments, name='doctor_appointments'),
    path(
        'appointments/<int:appointment_id>/status/',
        views.update_appointment_status,
        name='update_appointment_status',
    ),


]
