from django.contrib.auth import get_user_model
from rest_framework import serializers

from hospital.models import Department
from patients.models import Patient

from .models import Appointment

User = get_user_model()


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_code = serializers.CharField(source="patient.patient_id", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    doctor_name = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            "id", "patient", "patient_name", "patient_code", "department", "department_name",
            "doctor", "doctor_name", "scheduled_at", "duration_minutes", "status", "queue_number",
            "reason", "cancel_reason", "created_at",
        ]
        read_only_fields = ["status", "queue_number", "cancel_reason", "created_at"]

    def get_doctor_name(self, obj):
        return f"Dr. {obj.doctor.get_full_name() or obj.doctor.username}"


class AppointmentCreateSerializer(serializers.Serializer):
    # booked_by and status are never accepted from the client.
    patient = serializers.PrimaryKeyRelatedField(queryset=Patient.objects.all())
    department = serializers.PrimaryKeyRelatedField(queryset=Department.objects.all())
    doctor = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    scheduled_at = serializers.DateTimeField()
    duration_minutes = serializers.IntegerField(default=15)
    reason = serializers.CharField(required=False, allow_blank=True, max_length=255, default="")


class RescheduleSerializer(serializers.Serializer):
    scheduled_at = serializers.DateTimeField()
    duration_minutes = serializers.IntegerField(required=False)
    doctor = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False)
