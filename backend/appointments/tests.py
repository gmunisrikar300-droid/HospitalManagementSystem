from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import EmployeeProfile
from hospital.models import Department
from patients.models import Patient

User = get_user_model()


def make_employee(username, role, depts=()):
    u = User.objects.create_user(username, password="x-Strong-pass-1")
    p = EmployeeProfile.objects.create(user=u, role=role, employee_id=EmployeeProfile.next_employee_id(role))
    p.departments.set(depts)
    return u


def tomorrow_at(hour, minute=0):
    t = timezone.localtime() + timedelta(days=1)
    return t.replace(hour=hour, minute=minute, second=0, microsecond=0)


class AllocationTests(APITestCase):
    def setUp(self):
        self.surgery = Department.objects.create(name="General Surgery", code="GS")
        self.cardio = Department.objects.create(name="Cardiology", code="CA")
        self.rec = make_employee("rec1", "RECEPTIONIST")
        self.rec2 = make_employee("rec2", "RECEPTIONIST")
        self.doc1 = make_employee("doc1", "DOCTOR", [self.surgery])
        self.doc2 = make_employee("doc2", "DOCTOR", [self.surgery])
        self.cardiologist = make_employee("doc3", "DOCTOR", [self.cardio])
        self.patient = Patient.objects.create(
            full_name="Test Patient", date_of_birth="1990-01-01", gender="F", phone="9000000000", created_by=self.rec
        )

    def book(self, doctor, dept=None, when=None, user=None):
        self.client.force_authenticate(user or self.rec)
        return self.client.post("/api/appointments/", {
            "patient": self.patient.pk, "department": (dept or self.surgery).pk,
            "doctor": doctor.pk, "scheduled_at": (when or tomorrow_at(10)).isoformat(),
        }, format="json")

    def test_receptionist_books_and_doctor_sees_it(self):
        self.assertEqual(self.book(self.doc1).status_code, 201)
        self.client.force_authenticate(self.doc1)
        self.assertEqual(self.client.get("/api/appointments/").data["count"], 1)

    def test_other_doctor_cannot_see_it(self):
        self.book(self.doc1)
        self.client.force_authenticate(self.doc2)
        self.assertEqual(self.client.get("/api/appointments/").data["count"], 0)
        self.assertEqual(self.client.get("/api/patients/").data["count"], 0)

    def test_doctor_not_in_department_rejected(self):
        self.assertEqual(self.book(self.cardiologist, dept=self.surgery).status_code, 400)

    def test_inactive_doctor_rejected(self):
        p = self.doc1.employee_profile
        p.is_active_employee = False
        p.save()
        self.assertEqual(self.book(self.doc1).status_code, 400)

    def test_double_booking_rejected(self):
        self.assertEqual(self.book(self.doc1).status_code, 201)
        self.assertEqual(self.book(self.doc1, user=self.rec2).status_code, 400)
        self.assertEqual(self.book(self.doc1, when=tomorrow_at(10, 30)).status_code, 201)

    def test_doctor_cannot_book(self):
        self.assertEqual(self.book(self.doc1, user=self.doc1).status_code, 403)

    def test_past_and_after_hours_rejected(self):
        self.assertEqual(self.book(self.doc1, when=timezone.now() - timedelta(hours=1)).status_code, 400)
        self.assertEqual(self.book(self.doc1, when=tomorrow_at(23)).status_code, 400)

    def test_unauthenticated_rejected(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/appointments/").status_code, 401)

    def test_employee_api_admin_only(self):
        self.client.force_authenticate(self.rec)
        self.assertEqual(self.client.get("/api/employees/").status_code, 403)
