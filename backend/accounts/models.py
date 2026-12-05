from django.conf import settings
from django.db import models


class EmployeeProfile(models.Model):
    ROLE_CHOICES = [
        ("ADMIN", "Admin"),
        ("RECEPTIONIST", "Receptionist"),
        ("DOCTOR", "Doctor"),
        ("NURSE", "Nurse"),
        ("LAB", "Laboratory"),
        ("PHARMACIST", "Pharmacist"),
        ("BILLING", "Billing"),
    ]
    ID_PREFIX = {
        "ADMIN": "ADM", "RECEPTIONIST": "REC", "DOCTOR": "DOC", "NURSE": "NUR",
        "LAB": "LAB", "PHARMACIST": "PHA", "BILLING": "BIL",
    }

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="employee_profile")
    employee_id = models.CharField(max_length=30, unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15, blank=True)
    branch = models.ForeignKey("hospital.Branch", null=True, blank=True, on_delete=models.PROTECT, related_name="employees")
    departments = models.ManyToManyField("hospital.Department", blank=True, related_name="employees")
    specialties = models.ManyToManyField("hospital.Specialty", blank=True, related_name="employees")
    is_active_employee = models.BooleanField(default=True)

    def __str__(self):
        return self.employee_id

    @classmethod
    def next_employee_id(cls, role):
        prefix = cls.ID_PREFIX[role]
        last = cls.objects.filter(employee_id__startswith=prefix).order_by("-employee_id").first()
        number = int(last.employee_id[len(prefix):]) + 1 if last else 1
        return f"{prefix}{number:04d}"
