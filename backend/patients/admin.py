from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("patient_id", "full_name", "date_of_birth", "phone", "is_active")
    search_fields = ("patient_id", "full_name", "phone")
