from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsGymAdmin(BasePermission):
    """Only users with the Administrador role may use the backoffice."""

    message = 'Solo un administrador puede acceder a este recurso.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_gym_admin)


class IsGymAdminOrReadOnly(BasePermission):
    """Any authenticated user can read; only administrators can write."""

    message = 'Solo un administrador puede modificar este recurso.'

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return request.method in SAFE_METHODS or user.is_gym_admin
