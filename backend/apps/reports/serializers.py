from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers


REPORT_TYPES = ('morosidad', 'facturacion', 'asistencia')
EXPORT_FORMATS = ('json', 'pdf', 'excel')


class ReportFilterSerializer(serializers.Serializer):
    """Validates the advanced filters of /api/reportes/."""

    type = serializers.ChoiceField(choices=REPORT_TYPES)
    export = serializers.ChoiceField(choices=EXPORT_FORMATS, default='json')
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    plan = serializers.IntegerField(required=False, min_value=1)
    gym_class = serializers.IntegerField(required=False, min_value=1)

    def validate(self, attrs):
        today = timezone.localdate()
        attrs.setdefault('date_to', today)
        attrs.setdefault('date_from', attrs['date_to'] - timedelta(days=30))

        if attrs['date_from'] > attrs['date_to']:
            raise serializers.ValidationError(
                {'date_from': 'La fecha desde no puede ser posterior a la fecha hasta.'}
            )

        return attrs
