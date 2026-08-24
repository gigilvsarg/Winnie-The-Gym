from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Plan(models.Model):
    """Commercial membership plan offered by the gym."""

    name = models.CharField('nombre', max_length=80, unique=True)
    description = models.TextField('descripción', blank=True)
    price = models.DecimalField(
        'precio', max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    duration_days = models.PositiveIntegerField(
        'duración en días', validators=[MinValueValidator(1)]
    )
    weekly_class_credits = models.PositiveIntegerField('clases por semana', default=0)
    is_active = models.BooleanField('activo', default=True)
    created_at = models.DateTimeField('creado', auto_now_add=True)
    updated_at = models.DateTimeField('actualizado', auto_now=True)

    class Meta:
        verbose_name = 'plan'
        verbose_name_plural = 'planes'
        ordering = ('name',)

    def __str__(self):
        return self.name

    @property
    def monthly_price(self):
        """Price normalised to 30 days, so plans of different lengths are comparable."""
        return round(self.price * 30 / self.duration_days, 2)


class SubscriptionStatus(models.TextChoices):
    ACTIVE = 'active', 'Activa'
    EXPIRED = 'expired', 'Vencida'
    CANCELLED = 'cancelled', 'Cancelada'


class Subscription(models.Model):
    """A member's subscription to a plan for a concrete date range."""

    member = models.ForeignKey(
        'members.Member', on_delete=models.CASCADE, related_name='subscriptions', verbose_name='socio'
    )
    plan = models.ForeignKey(
        Plan, on_delete=models.PROTECT, related_name='subscriptions', verbose_name='plan'
    )
    start_date = models.DateField('inicio')
    end_date = models.DateField('fin', blank=True)
    status = models.CharField(
        'estado', max_length=20, choices=SubscriptionStatus.choices, default=SubscriptionStatus.ACTIVE
    )
    created_at = models.DateTimeField('creado', auto_now_add=True)

    class Meta:
        verbose_name = 'suscripción'
        verbose_name_plural = 'suscripciones'
        ordering = ('-start_date',)

    def __str__(self):
        return f'{self.member} · {self.plan}'

    def save(self, *args, **kwargs):
        if not self.end_date:
            self.end_date = self.start_date + timedelta(days=self.plan.duration_days)
        super().save(*args, **kwargs)

    def clean(self):
        if self.end_date and self.end_date <= self.start_date:
            raise ValidationError({'end_date': 'La fecha de fin debe ser posterior al inicio.'})

    def is_current(self, on_date=None):
        on_date = on_date or timezone.localdate()
        return (
            self.status == SubscriptionStatus.ACTIVE
            and self.start_date <= on_date <= self.end_date
        )


class PaymentMethod(models.TextChoices):
    CASH = 'cash', 'Efectivo'
    CARD = 'card', 'Tarjeta'
    TRANSFER = 'transfer', 'Transferencia'


class Payment(models.Model):
    """A charge generated for a subscription, paid or pending."""

    subscription = models.ForeignKey(
        Subscription, on_delete=models.CASCADE, related_name='payments', verbose_name='suscripción'
    )
    amount = models.DecimalField(
        'importe', max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    due_date = models.DateField('vencimiento')
    paid_at = models.DateField('fecha de pago', null=True, blank=True)
    method = models.CharField(
        'medio de pago', max_length=20, choices=PaymentMethod.choices, blank=True
    )

    class Meta:
        verbose_name = 'pago'
        verbose_name_plural = 'pagos'
        ordering = ('-due_date',)

    def __str__(self):
        return f'{self.subscription.member} · {self.amount:.2f}'

    @property
    def is_paid(self):
        return self.paid_at is not None

    def is_overdue(self, on_date=None):
        return not self.is_paid and self.due_date < (on_date or timezone.localdate())

    def days_overdue(self, on_date=None):
        on_date = on_date or timezone.localdate()
        return (on_date - self.due_date).days if self.is_overdue(on_date) else 0
