from rest_framework import viewsets

from accounts.permissions import IsAdminRole

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("user")
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminRole]
    filterset_fields = None

    def get_queryset(self):
        qs = super().get_queryset()
        action = self.request.query_params.get("action")
        return qs.filter(action=action) if action else qs
