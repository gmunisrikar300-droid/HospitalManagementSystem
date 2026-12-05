"""Create synthetic demo data for LOCAL DEVELOPMENT ONLY."""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from accounts.models import EmployeeProfile
from hospital.models import Branch, Department, Specialty

User = get_user_model()
DEMO_PASSWORD = "Demo#Pass2026"


class Command(BaseCommand):
    help = "Seed departments, an admin, 2 receptionists and 4 doctors (dev only)."

    def handle(self, *args, **opts):
        if not settings.DEBUG:
            raise CommandError("seed_demo refuses to run when DEBUG is off.")
        branch, _ = Branch.objects.get_or_create(code="MAIN", defaults={"name": "Main Hospital"})
        depts = {}
        for name, code in [
            ("General Surgery", "GSURG"), ("Cardiology", "CARD"), ("Neurology", "NEURO"),
            ("Orthopedics", "ORTHO"), ("Pediatrics", "PED"), ("Dermatology", "DERM"),
            ("ENT", "ENT"), ("Gynecology", "GYN"), ("Urology", "URO"),
        ]:
            depts[code], _ = Department.objects.get_or_create(code=code, defaults={"name": name})
        Specialty.objects.get_or_create(name="General Surgeon", department=depts["GSURG"])
        Specialty.objects.get_or_create(name="Cardiologist", department=depts["CARD"])

        people = [
            ("admin1", "Hospital", "Admin", "ADMIN", []),
            ("reception1", "Receptionist", "One", "RECEPTIONIST", []),
            ("reception2", "Receptionist", "Two", "RECEPTIONIST", []),
            ("surgeon1", "Ravi", "Kumar", "DOCTOR", ["GSURG"]),
            ("surgeon2", "Anitha", "Reddy", "DOCTOR", ["GSURG"]),
            ("cardio1", "Suresh", "Varma", "DOCTOR", ["CARD"]),
            ("cardio2", "Lakshmi", "Rao", "DOCTOR", ["CARD"]),
        ]
        for username, first, last, role, codes in people:
            user, created = User.objects.get_or_create(username=username, defaults={"first_name": first, "last_name": last})
            if created:
                user.set_password(DEMO_PASSWORD)
                user.is_staff = role == "ADMIN"
                user.is_superuser = role == "ADMIN"
                user.save()
                profile = EmployeeProfile.objects.create(
                    user=user, role=role, branch=branch, employee_id=EmployeeProfile.next_employee_id(role)
                )
                profile.departments.set([depts[c] for c in codes])
                self.stdout.write(f"  {profile.employee_id}: {username}")
        self.stdout.write(self.style.SUCCESS(f"Done. Demo password for all users: {DEMO_PASSWORD}"))
