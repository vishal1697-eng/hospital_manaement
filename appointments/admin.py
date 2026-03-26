# from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import AppointmentSlot

admin.site.register(AppointmentSlot)

from .models import Appointment

admin.site.register(Appointment)