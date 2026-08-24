from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import GymClass


class GymClassSerializer(serializers.ModelSerializer):
    weekday_display = serializers.CharField(source='get_weekday_display', read_only=True)
    booked_slots = serializers.SerializerMethodField()
    available_slots = serializers.SerializerMethodField()

    class Meta:
        model = GymClass
        fields = (
            'id',
            'name',
            'description',
            'instructor',
            'weekday',
            'weekday_display',
            'start_time',
            'end_time',
            'max_capacity',
            'is_active',
            'booked_slots',
            'available_slots',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_booked_slots(self, gym_class):
        return gym_class.booked_slots(self._reference_date(gym_class))

    def get_available_slots(self, gym_class):
        return gym_class.available_slots(self._reference_date(gym_class))

    def _reference_date(self, gym_class):
        """Next occurrence of the class, so capacity is reported for an upcoming session."""
        today = timezone.localdate()
        days_ahead = (gym_class.weekday - today.weekday()) % 7
        return today + timedelta(days=days_ahead)

    def validate(self, attrs):
        current = self.instance
        start_time = attrs.get('start_time', current.start_time if current else None)
        end_time = attrs.get('end_time', current.end_time if current else None)

        if start_time and end_time and end_time <= start_time:
            raise serializers.ValidationError(
                {'end_time': 'La hora de fin debe ser posterior a la de inicio.'}
            )

        max_capacity = attrs.get('max_capacity')
        if self.instance is not None and max_capacity is not None:
            booked = self.instance.booked_slots(self._reference_date(self.instance))
            if max_capacity < booked:
                raise serializers.ValidationError(
                    {
                        'max_capacity': (
                            f'Ya hay {booked} reservas para la próxima clase: '
                            'el cupo no puede ser menor.'
                        )
                    }
                )

        return attrs
