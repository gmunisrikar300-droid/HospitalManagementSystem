from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.response import Response

from accounts.permissions import IsReceptionOrAdmin, IsStaffRole, role_of
from audit.services import log

from .models import Patient
from .serializers import PatientBriefSerializer, PatientSerializer


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]  # deactivate, never delete

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsStaffRole()]
        return [IsReceptionOrAdmin()]

    def get_queryset(self):
        role = role_of(self.request.user)
        qs = Patient.objects.all()
        if role == "DOCTOR":
            # A doctor only reaches patients allocated to them, not the whole department.
            qs = qs.filter(appointment__doctor=self.request.user).distinct()
        elif role not in ("ADMIN", "RECEPTIONIST"):
            qs = qs.none()
        q = self.request.query_params.get("q", "").strip()
        if q:
            qs = qs.filter(Q(full_name__icontains=q) | Q(patient_id__icontains=q) | Q(phone__icontains=q))
        return qs

    def retrieve(self, request, *args, **kwargs):
        obj = self.get_object()
        log(request, "PATIENT_VIEWED", obj)
        return Response(self.get_serializer(obj).data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data

        # Duplicate detection: same DOB plus same phone or same name.
        dupes = Patient.objects.filter(date_of_birth=d["date_of_birth"]).filter(
            Q(phone=d["phone"]) | Q(full_name__iexact=d["full_name"])
        )
        if dupes.exists() and not request.data.get("confirm_not_duplicate"):
            return Response(
                {
                    "detail": "Possible duplicate patient. Review the matches, then confirm to register anyway.",
                    "duplicates": PatientBriefSerializer(dupes[:5], many=True).data,
                },
                status=status.HTTP_409_CONFLICT,
            )
        patient = serializer.save(created_by=request.user)
        log(request, "PATIENT_CREATED", patient, forced_duplicate=bool(dupes.exists()))
        return Response(self.get_serializer(patient).data, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        obj = serializer.save()
        log(self.request, "PATIENT_UPDATED", obj)
