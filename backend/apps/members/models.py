from django.conf import settings
from django.db import models
from django.utils import timezone


class Member(models.Model):
    """Gym member profile attached to a user account."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='member',
        verbose_name='usuario',
    )
    dni = models.CharField('DNI', max_length=15, unique=True)
    phone = models.CharField('teléfono', max_length=30, blank=True)
    birth_date = models.DateField('fecha de nacimiento', null=True, blank=True)
    medical_certificate_expires_at = models.DateField(
        'vencimiento del certificado médico', null=True, blank=True
    )
    is_active = models.BooleanField('activo', default=True)
    created_at = models.DateTimeField('creado', auto_now_add=True)

    class Meta:
        verbose_name = 'socio'
        verbose_name_plural = 'socios'
        ordering = ('user__last_name', 'user__first_name')

    def __str__(self):
        return f'{self.full_name} ({self.dni})'

    @property
    def full_name(self):
        return f'{self.user.first_name} {self.user.last_name}'.strip() or self.user.email

    def has_valid_medical_certificate(self, on_date=None):
        if self.medical_certificate_expires_at is None:
            return False
        return self.medical_certificate_expires_at >= (on_date or timezone.localdate())
