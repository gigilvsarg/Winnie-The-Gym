from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Weekday(models.IntegerChoices):
    MONDAY = 0, 'Lunes'
    TUESDAY = 1, 'Martes'
    WEDNESDAY = 2, 'Miércoles'
    THURSDAY = 3, 'Jueves'
    FRIDAY = 4, 'Viernes'
    SATURDAY = 5, 'Sábado'
    SUNDAY = 6, 'Domingo'


class GymClass(models.Model):
    """A recurring group class with a weekly slot and a capacity cap."""

    name = models.CharField('nombre', max_length=80)
    description = models.TextField('descripción', blank=True)
    instructor = models.CharField('profesor', max_length=80, blank=True)
    weekday = models.IntegerField('día', choices=Weekday.choices)
    start_time = models.TimeField('hora de inicio')
    end_time = models.TimeField('hora de fin')
    max_capacity = models.PositiveIntegerField('cupo máximo', validators=[MinValueValidator(1)])
    is_active = models.BooleanField('activa', default=True)
    created_at = models.DateTimeField('creada', auto_now_add=True)
    updated_at = models.DateTimeField('actualizada', auto_now=True)

    class Meta:
        verbose_name = 'clase'
        verbose_name_plural = 'clases'
        ordering = ('weekday', 'start_time')
        constraints = [
            models.UniqueConstraint(
                fields=('name', 'weekday', 'start_time'), name='unique_class_slot'
            )
        ]

    def __str__(self):
        return f'{self.name} · {self.get_weekday_display()} {self.start_time:%H:%M}'

    def clean(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError({'end_time': 'La hora de fin debe ser posterior a la de inicio.'})

    def booked_slots(self, on_date):
        return self.reservations.filter(date=on_date).exclude(
            status=ReservationStatus.CANCELLED
        ).count()

    def available_slots(self, on_date):
        return max(self.max_capacity - self.booked_slots(on_date), 0)

    def is_full(self, on_date):
        return self.available_slots(on_date) == 0


class ReservationStatus(models.TextChoices):
    BOOKED = 'booked', 'Reservada'
    ATTENDED = 'attended', 'Asistió'
    CANCELLED = 'cancelled', 'Cancelada'
    NO_SHOW = 'no_show', 'No asistió'


class Reservation(models.Model):
    """A member's booking of a class on a concrete date."""

    gym_class = models.ForeignKey(
        GymClass, on_delete=models.CASCADE, related_name='reservations', verbose_name='clase'
    )
    member = models.ForeignKey(
        'members.Member', on_delete=models.CASCADE, related_name='reservations', verbose_name='socio'
    )
    date = models.DateField('fecha')
    status = models.CharField(
        'estado', max_length=20, choices=ReservationStatus.choices, default=ReservationStatus.BOOKED
    )
    created_at = models.DateTimeField('creada', auto_now_add=True)

    class Meta:
        verbose_name = 'reserva'
        verbose_name_plural = 'reservas'
        ordering = ('-date', 'gym_class__start_time')
        constraints = [
            models.UniqueConstraint(
                fields=('gym_class', 'member', 'date'), name='unique_member_reservation_per_date'
            )
        ]

    def __str__(self):
        return f'{self.member} · {self.gym_class.name} · {self.date:%d/%m/%Y}'

    def clean(self):
        if self.date and self.date.weekday() != self.gym_class.weekday:
            raise ValidationError({'date': 'La fecha no corresponde al día de la clase.'})
