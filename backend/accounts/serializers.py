from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import EmployeeProfile

User = get_user_model()


class HmsTokenSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        profile = getattr(self.user, "employee_profile", None)
        if profile is None or not profile.is_active_employee:
            raise serializers.ValidationError("This account is not an active employee account.")
        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        profile = user.employee_profile
        token["role"] = profile.role
        token["employee_id"] = profile.employee_id
        return token


class MeSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="employee_profile.role")
    employee_id = serializers.CharField(source="employee_profile.employee_id")
    departments = serializers.PrimaryKeyRelatedField(source="employee_profile.departments", many=True, read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "email", "role", "employee_id", "departments"]


class DoctorSummarySerializer(serializers.ModelSerializer):
    """What reception needs to pick a doctor."""

    id = serializers.IntegerField(source="user_id")
    name = serializers.SerializerMethodField()
    specialties = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")

    class Meta:
        model = EmployeeProfile
        fields = ["id", "employee_id", "name", "specialties"]

    def get_name(self, obj):
        full = obj.user.get_full_name().strip() or obj.user.username
        return f"Dr. {full}"


class EmployeeSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username")
    first_name = serializers.CharField(source="user.first_name", required=False, allow_blank=True)
    last_name = serializers.CharField(source="user.last_name", required=False, allow_blank=True)
    email = serializers.EmailField(source="user.email", required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, required=False, style={"input_type": "password"})

    class Meta:
        model = EmployeeProfile
        fields = [
            "id", "employee_id", "username", "first_name", "last_name", "email", "password",
            "role", "phone", "branch", "departments", "specialties", "is_active_employee",
        ]
        read_only_fields = ["employee_id"]

    def validate_username(self, value):
        qs = User.objects.filter(username__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise serializers.ValidationError("This username is already taken.")
        return value

    def validate(self, attrs):
        if not self.instance and not attrs.get("password"):
            raise serializers.ValidationError({"password": "A password is required for a new employee."})
        if attrs.get("password"):
            validate_password(attrs["password"])
        specialties = attrs.get("specialties") or []
        departments = attrs.get("departments")
        if departments is not None:
            allowed = {d.pk for d in departments}
            bad = [s.name for s in specialties if s.department_id not in allowed]
            if bad:
                raise serializers.ValidationError({"specialties": f"Not in the selected departments: {', '.join(bad)}"})
        return attrs

    @transaction.atomic
    def create(self, validated):
        user_data = validated.pop("user")
        password = validated.pop("password")
        departments = validated.pop("departments", [])
        specialties = validated.pop("specialties", [])
        user = User(**user_data)
        user.set_password(password)
        user.save()
        profile = EmployeeProfile.objects.create(
            user=user, employee_id=EmployeeProfile.next_employee_id(validated["role"]), **validated
        )
        profile.departments.set(departments)
        profile.specialties.set(specialties)
        return profile

    @transaction.atomic
    def update(self, instance, validated):
        user_data = validated.pop("user", {})
        password = validated.pop("password", None)
        departments = validated.pop("departments", None)
        specialties = validated.pop("specialties", None)
        user = instance.user
        for k, v in user_data.items():
            setattr(user, k, v)
        if password:
            user.set_password(password)
        for k, v in validated.items():
            setattr(instance, k, v)
        user.is_active = instance.is_active_employee
        user.save()
        instance.save()
        if departments is not None:
            instance.departments.set(departments)
        if specialties is not None:
            instance.specialties.set(specialties)
        return instance
