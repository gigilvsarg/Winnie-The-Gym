from rest_framework import serializers

from .models import Plan


class PlanSerializer(serializers.ModelSerializer):
    monthly_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    active_subscriptions = serializers.SerializerMethodField()

    class Meta:
        model = Plan
        fields = (
            'id',
            'name',
            'description',
            'price',
            'duration_days',
            'weekly_class_credits',
            'is_active',
            'monthly_price',
            'active_subscriptions',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_active_subscriptions(self, plan):
        return getattr(plan, 'active_subscriptions_count', None)

    def validate_name(self, value):
        return value.strip()

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor a 0.')
        return value
