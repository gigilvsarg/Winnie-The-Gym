from rest_framework.exceptions import ValidationError
from rest_framework.viewsets import ModelViewSet

from apps.users.permissions import IsGymAdminOrReadOnly

from .models import GymClass, ReservationStatus
from .serializers import GymClassSerializer


class GymClassViewSet(ModelViewSet):
    """CRUD of group classes, schedules and capacity (/admin/clases)."""

    serializer_class = GymClassSerializer
    permission_classes = (IsGymAdminOrReadOnly,)

    def get_queryset(self):
        queryset = GymClass.objects.all()

        weekday = self.request.query_params.get('weekday')
        if weekday is not None and weekday.isdigit():
            queryset = queryset.filter(weekday=int(weekday))

        is_active = self.request.query_params.get('is_active')
        if is_active in ('true', 'false'):
            queryset = queryset.filter(is_active=is_active == 'true')

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)

        return queryset

    def perform_destroy(self, instance):
        """Classes with live bookings are deactivated instead of deleted."""
        if instance.reservations.exclude(status=ReservationStatus.CANCELLED).exists():
            raise ValidationError(
                {'detail': 'La clase tiene reservas activas: desactivala en lugar de borrarla.'}
            )
        instance.delete()
