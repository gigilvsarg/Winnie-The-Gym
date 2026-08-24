from django.db import models


class AccessResult(models.TextChoices):
    GRANTED = 'granted', 'Permitido'
    DENIED = 'denied', 'Rechazado'


class AccessLog(models.Model):
    """Entry attempt recorded by the QR terminal, used by the attendance report."""

    member = models.ForeignKey(
        'members.Member', on_delete=models.CASCADE, related_name='access_logs', verbose_name='socio'
    )
    timestamp = models.DateTimeField('fecha y hora')
    result = models.CharField('resultado', max_length=20, choices=AccessResult.choices)
    reason = models.CharField('motivo', max_length=120, blank=True)

    class Meta:
        verbose_name = 'ingreso'
        verbose_name_plural = 'ingresos'
        ordering = ('-timestamp',)
        indexes = [models.Index(fields=('timestamp',))]

    def __str__(self):
        return f'{self.member} · {self.timestamp:%d/%m/%Y %H:%M} · {self.get_result_display()}'

    @property
    def was_granted(self):
        return self.result == AccessResult.GRANTED
