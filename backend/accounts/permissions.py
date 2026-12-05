from rest_framework.permissions import BasePermission


def role_of(user):
    """Role of an authenticated, active employee, else None."""
    if not user or not user.is_authenticated:
        return None
    profile = getattr(user, "employee_profile", None)
    if profile is None or not profile.is_active_employee or not user.is_active:
        return None
    return profile.role


class HasRole(BasePermission):
    roles = ()

    def has_permission(self, request, view):
        return role_of(request.user) in self.roles


class IsAdminRole(HasRole):
    roles = ("ADMIN",)


class IsReceptionOrAdmin(HasRole):
    roles = ("RECEPTIONIST", "ADMIN")


class IsDoctor(HasRole):
    roles = ("DOCTOR",)


class IsStaffRole(HasRole):
    roles = ("ADMIN", "RECEPTIONIST", "DOCTOR", "NURSE", "LAB", "PHARMACIST", "BILLING")
