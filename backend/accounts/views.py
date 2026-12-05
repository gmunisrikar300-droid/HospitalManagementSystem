from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from audit.services import log

from .models import EmployeeProfile
from .permissions import IsAdminRole, IsStaffRole
from .serializers import EmployeeSerializer, HmsTokenSerializer, MeSerializer


class LoginView(TokenObtainPairView):
    serializer_class = HmsTokenSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            from django.contrib.auth import get_user_model
            user = get_user_model().objects.filter(username=request.data.get("username")).first()
            log(request, "LOGIN", user=user)
        else:
            log(request, "LOGIN_FAILED", username=str(request.data.get("username", ""))[:150])
        return response


class RefreshView(TokenRefreshView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


class LogoutView(APIView):
    def post(self, request):
        try:
            RefreshToken(request.data.get("refresh", "")).blacklist()
        except TokenError:
            pass
        log(request, "LOGOUT")
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    permission_classes = [IsStaffRole]

    def get(self, request):
        return Response(MeSerializer(request.user).data)


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = (
        EmployeeProfile.objects.select_related("user", "branch")
        .prefetch_related("departments", "specialties")
        .order_by("employee_id")
    )
    serializer_class = EmployeeSerializer
    permission_classes = [IsAdminRole]
    http_method_names = ["get", "post", "patch", "head", "options"]  # deactivate, never delete

    def get_queryset(self):
        qs = super().get_queryset()
        role = self.request.query_params.get("role")
        return qs.filter(role=role) if role else qs

    def perform_create(self, serializer):
        obj = serializer.save()
        log(self.request, "EMPLOYEE_CREATED", obj, role=obj.role)

    def perform_update(self, serializer):
        obj = serializer.save()
        log(self.request, "EMPLOYEE_UPDATED", obj)

    def _set_active(self, request, active):
        profile = self.get_object()
        if profile.user_id == request.user.id and not active:
            return Response({"detail": "You cannot deactivate your own account."}, status=400)
        profile.is_active_employee = active
        profile.user.is_active = active
        profile.user.save(update_fields=["is_active"])
        profile.save(update_fields=["is_active_employee"])
        log(request, "EMPLOYEE_ACTIVATED" if active else "EMPLOYEE_DEACTIVATED", profile)
        return Response(self.get_serializer(profile).data)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        return self._set_active(request, False)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        return self._set_active(request, True)
