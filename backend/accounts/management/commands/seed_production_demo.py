
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import EmployeeProfile
from hospital.models import Branch, Department, Specialty

User = get_user_model()


class Command(BaseCommand):
    help = "Create or update the HMS demo accounts."

    def handle(self, *args, **options):

        if os.getenv("DEMO_SEED_ENABLED") != "1":
            raise CommandError("Demo seeding is not enabled.")

        password = os.getenv("DEMO_USER_PASSWORD")

        if not password or len(password) < 12:
            raise CommandError(
                "Set DEMO_USER_PASSWORD (minimum 12 characters)."
            )

        people = [
            ("admin1", "Hospital", "Admin", "ADMIN", []),
            ("reception1", "Receptionist", "One", "RECEPTIONIST", []),
            ("reception2", "Receptionist", "Two", "RECEPTIONIST", []),
            ("surgeon1", "Ravi", "Kumar", "DOCTOR", ["GSURG"]),
            ("surgeon2", "Anitha", "Reddy", "DOCTOR", ["GSURG"]),
            ("cardio1", "Suresh", "Varma", "DOCTOR", ["CARD"]),
            ("cardio2", "Lakshmi", "Rao", "DOCTOR", ["CARD"]),
        ]

        with transaction.atomic():

            branch, _ = Branch.objects.get_or_create(
                code="MAIN",
                defaults={"name": "Main Hospital"}
            )

            departments = {}

            for name, code in [
                ("General Surgery", "GSURG"),
                ("Cardiology", "CARD"),
                ("Neurology", "NEURO"),
                ("Orthopedics", "ORTHO"),
                ("Pediatrics", "PED"),
                ("Dermatology", "DERM"),
                ("ENT", "ENT"),
                ("Gynecology", "GYN"),
                ("Urology", "URO"),
            ]:
                departments[code], _ = Department.objects.get_or_create(
                    code=code,
                    defaults={"name": name}
                )

            specialties = {}

            for name, code in [
                ("General Surgeon", "GSURG"),
                ("Cardiologist", "CARD"),
            ]:
                specialties[code], _ = Specialty.objects.get_or_create(
                    name=name,
                    department=departments[code]
                )

            for username, first, last, role, codes in people:

                user, created = User.objects.get_or_create(
                    username=username,
                    defaults={
                        "first_name": first,
                        "last_name": last,
                    }
                )

                user.first_name = first
                user.last_name = last
                user.is_active = True
                user.is_staff = role == "ADMIN"
                user.is_superuser = role == "ADMIN"

                # Explicitly set/reset the demo password.
                user.set_password(password)
                user.save()

                profile, profile_created = (
                    EmployeeProfile.objects.get_or_create(
                        user=user,
                        defaults={
                            "role": role,
                            "branch": branch,
                            "employee_id":
                                EmployeeProfile.next_employee_id(role),
                        }
                    )
                )

                profile.role = role
                profile.branch = branch
                profile.is_active_employee = True
                profile.save()

                profile.departments.set(
                    [departments[code] for code in codes]
                )

                if role == "DOCTOR":
                    profile.specialties.set(
                        [specialties[code] for code in codes]
                    )
                else:
                    profile.specialties.clear()

                self.stdout.write(
                    self.style.SUCCESS(f"Created/updated: {username}")
                )

        self.stdout.write(
            self.style.SUCCESS("All seven demo accounts are ready.")
        )
