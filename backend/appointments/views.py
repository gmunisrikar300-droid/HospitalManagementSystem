from django.utils.dateparse import parse_date
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.permissions import IsDoctor, IsReceptionOrAdmin, IsStaffRole, role_of
from audit.services import log

from . import services
from .models import Appointment
from .serializers import AppointmentCreateSerializer, AppointmentSerializer, RescheduleSerializer


class AppointmentViewSet(viewsets.GenericViewSet,
                         mixins.ListModelMixin,
                         mixins.RetrieveModelMixin):
    serializer_class = AppointmentSerializer

    def get_permissions(self):
        if self.action in ("start", "complete"):
            return [IsDoctor()]
        if self.action in ("list", "retrieve"):
            return [IsStaffRole()]
        return [IsReceptionOrAdmin()]

    def get_queryset(self):
        role = role_of(self.request.user)
        qs = Appointment.objects.select_related("patient", "department", "doctor")
        if role == "DOCTOR":
            qs = qs.filter(doctor=self.request.user)  # enforced on the server, not in React
        elif role not in ("ADMIN", "RECEPTIONIST"):
            qs = qs.none()
        p = self.request.query_params
        if p.get("date") and parse_date(p["date"]):
            qs = qs.filter(scheduled_at__date=parse_date(p["date"]))
        if p.get("status"):
            qs = qs.filter(status=p["status"])
        if p.get("doctor") and role != "DOCTOR":
            qs = qs.filter(doctor_id=p["doctor"])
        return qs

    def create(self, request):
        s = AppointmentCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        appt = services.book(booked_by=request.user, **s.validated_data)
        log(request, "APPOINTMENT_BOOKED", appt, doctor=appt.doctor_id, patient=appt.patient_id)
        return Response(self.get_serializer(appt).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def reschedule(self, request, pk=None):
        s = RescheduleSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        appt = services.reschedule(self.get_object(), **s.validated_data)
        log(request, "APPOINTMENT_RESCHEDULED", appt)
        return Response(self.get_serializer(appt).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        appt = services.cancel(self.get_object(), request.data.get("reason", ""))
        log(request, "APPOINTMENT_CANCELLED", appt)
        return Response(self.get_serializer(appt).data)

    @action(detail=True, methods=["post"], url_path="check-in")
    def check_in(self, request, pk=None):
        appt = services.check_in(self.get_object())
        log(request, "APPOINTMENT_CHECKED_IN", appt)
        return Response(self.get_serializer(appt).data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        appt = services.doctor_transition(self.get_object(), Appointment.Status.IN_CONSULTATION)
        return Response(self.get_serializer(appt).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        appt = services.doctor_transition(self.get_object(), Appointment.Status.COMPLETED)
        log(request, "APPOINTMENT_COMPLETED", appt)
        return Response(self.get_serializer(appt).data)
