from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.models import EmployeeProfile
from accounts.permissions import IsAdminRole, IsReceptionOrAdmin
from accounts.serializers import DoctorSummarySerializer
from audit.services import log

from .models import Branch, Department, Specialty
from .serializers import BranchSerializer, DepartmentSerializer, SpecialtySerializer


class AdminWritesMixin:
    """Any authenticated employee may read; only admins may write."""

    def get_permissions(self):
        if self.action in ("list", "retrieve", "doctors"):
            return [IsAuthenticated()]
        return [IsAdminRole()]

    def perform_create(self, serializer):
        obj = serializer.save()
        log(self.request, f"{obj.__class__.__name__.upper()}_CREATED", obj)

    def perform_update(self, serializer):
        obj = serializer.save()
        log(self.request, f"{obj.__class__.__name__.upper()}_UPDATED", obj)


class DepartmentViewSet(AdminWritesMixin, viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by("name")
    serializer_class = DepartmentSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]  # deactivate, never delete

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.query_params.get("active") == "1":
            qs = qs.filter(is_active=True)
        return qs

    @action(detail=True, methods=["get"], permission_classes=[IsReceptionOrAdmin])
    def doctors(self, request, pk=None):
        """Active doctors assigned to this department (drives the booking form)."""
        dept = self.get_object()
        profiles = (
            EmployeeProfile.objects.filter(
                role="DOCTOR", is_active_employee=True, user__is_active=True, departments=dept
            )
            .select_related("user")
            .prefetch_related("specialties")
            .order_by("user__first_name", "user__last_name")
        )
        return Response(DoctorSummarySerializer(profiles, many=True).data)


class SpecialtyViewSet(AdminWritesMixin, viewsets.ModelViewSet):
    queryset = Specialty.objects.select_related("department").order_by("name")
    serializer_class = SpecialtySerializer
    http_method_names = ["get", "post", "patch", "head", "options"]


class BranchViewSet(AdminWritesMixin, viewsets.ModelViewSet):
    queryset = Branch.objects.all().order_by("name")
    serializer_class = BranchSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]
