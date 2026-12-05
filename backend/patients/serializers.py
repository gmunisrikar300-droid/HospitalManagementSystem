from rest_framework import serializers

from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = [
            "id", "patient_id", "full_name", "date_of_birth", "gender", "phone", "email", "address",
            "emergency_contact_name", "emergency_contact_phone", "allergies", "medical_history",
            "branch", "is_active", "created_at",
        ]
        read_only_fields = ["patient_id", "created_at"]

    def validate_date_of_birth(self, value):
        from django.utils import timezone
        if value > timezone.localdate():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        return value


class PatientBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["id", "patient_id", "full_name", "date_of_birth", "gender", "phone"]
