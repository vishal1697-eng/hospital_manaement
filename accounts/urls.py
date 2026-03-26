from django.urls import path
from . import views

urlpatterns = [

    path('', views.landing_page, name='landing'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),

    path('register/', views.register_view, name='register'),

    path('login/', views.login_view, name='login'),

    path('logout/', views.logout_view, name='logout'),

    path('complete-profile/doctor/', views.complete_doctor_profile, name='complete_doctor_profile'),
    path('complete-profile/patient/', views.complete_patient_profile, name='complete_patient_profile'),
    path('complete-profile/lab/', views.complete_lab_profile, name='complete_lab_profile'),

]
