from django.db.models import Count, Q
from rest_framework.exceptions import ValidationError
from rest_framework.viewsets import ModelViewSet

from apps.users.permissions import IsGymAdminOrReadOnly

from .models import Plan, SubscriptionStatus
from .serializers import PlanSerializer


class PlanViewSet(ModelViewSet):
    """CRUD of the commercial plan catalogue (/admin/planes)."""

    serializer_class = PlanSerializer
    permission_classes = (IsGymAdminOrReadOnly,)

    def get_queryset(self):
        queryset = Plan.objects.annotate(
            active_subscriptions_count=Count(
                'subscriptions', filter=Q(subscriptions__status=SubscriptionStatus.ACTIVE)
            )
        )

        is_active = self.request.query_params.get('is_active')
        if is_active in ('true', 'false'):
            queryset = queryset.filter(is_active=is_active == 'true')

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)

        return queryset

    def perform_destroy(self, instance):
        """Plans with subscriptions are deactivated instead of deleted, to keep history."""
        if instance.subscriptions.exists():
            raise ValidationError(
                {'detail': 'El plan tiene suscripciones asociadas: desactivalo en lugar de borrarlo.'}
            )
        instance.delete()
