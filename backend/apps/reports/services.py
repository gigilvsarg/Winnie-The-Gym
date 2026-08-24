"""Report builders for the admin backoffice (/admin/reportes).

Each builder returns a ``Report``: a title, column definitions and plain rows,
so the same payload can be rendered as JSON, PDF or Excel without re-querying.
"""

from dataclasses import dataclass, field
from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone

from apps.access.models import AccessLog, AccessResult
from apps.classes.models import Reservation, ReservationStatus
from apps.memberships.models import Payment


@dataclass(frozen=True)
class Column:
    key: str
    label: str


@dataclass
class Report:
    title: str
    columns: list
    rows: list
    totals: dict = field(default_factory=dict)

    @property
    def headers(self):
        return [column.label for column in self.columns]

    def as_table(self):
        return [[row.get(column.key, '') for column in self.columns] for row in self.rows]


def overdue_report(as_of=None, plan_id=None):
    """Morosidad: unpaid charges whose due date has already passed."""
    as_of = as_of or timezone.localdate()

    payments = (
        Payment.objects.filter(paid_at__isnull=True, due_date__lt=as_of)
        .select_related('subscription__member__user', 'subscription__plan')
        .order_by('due_date')
    )
    if plan_id:
        payments = payments.filter(subscription__plan_id=plan_id)

    rows = [
        {
            'member': payment.subscription.member.full_name,
            'dni': payment.subscription.member.dni,
            'plan': payment.subscription.plan.name,
            'amount': payment.amount,
            'due_date': payment.due_date,
            'days_overdue': payment.days_overdue(as_of),
        }
        for payment in payments
    ]

    return Report(
        title=f'Morosidad al {as_of:%d/%m/%Y}',
        columns=[
            Column('member', 'Socio'),
            Column('dni', 'DNI'),
            Column('plan', 'Plan'),
            Column('amount', 'Importe'),
            Column('due_date', 'Vencimiento'),
            Column('days_overdue', 'Días de atraso'),
        ],
        rows=rows,
        totals={
            'payments': len(rows),
            'amount': sum((row['amount'] for row in rows), Decimal('0')),
        },
    )


def billing_report(date_from, date_to, plan_id=None):
    """Facturación: payments actually collected within the date range."""
    payments = (
        Payment.objects.filter(paid_at__gte=date_from, paid_at__lte=date_to)
        .select_related('subscription__member__user', 'subscription__plan')
        .order_by('paid_at')
    )
    if plan_id:
        payments = payments.filter(subscription__plan_id=plan_id)

    rows = [
        {
            'paid_at': payment.paid_at,
            'member': payment.subscription.member.full_name,
            'plan': payment.subscription.plan.name,
            'method': payment.get_method_display(),
            'amount': payment.amount,
        }
        for payment in payments
    ]

    return Report(
        title=f'Facturación del {date_from:%d/%m/%Y} al {date_to:%d/%m/%Y}',
        columns=[
            Column('paid_at', 'Fecha de pago'),
            Column('member', 'Socio'),
            Column('plan', 'Plan'),
            Column('method', 'Medio'),
            Column('amount', 'Importe'),
        ],
        rows=rows,
        totals={
            'payments': len(rows),
            'amount': payments.aggregate(total=Sum('amount'))['total'] or Decimal('0'),
        },
    )


def attendance_report(date_from, date_to, gym_class_id=None):
    """Asistencia: gym entries in the range, or attendance of a specific class."""
    if gym_class_id:
        reservations = (
            Reservation.objects.filter(
                gym_class_id=gym_class_id, date__gte=date_from, date__lte=date_to
            )
            .select_related('member__user', 'gym_class')
            .order_by('date')
        )
        rows = [
            {
                'date': reservation.date,
                'member': reservation.member.full_name,
                'detail': reservation.gym_class.name,
                'status': reservation.get_status_display(),
            }
            for reservation in reservations
        ]
        attended = sum(
            1 for reservation in reservations if reservation.status == ReservationStatus.ATTENDED
        )
        totals = {'reservations': len(rows), 'attended': attended}
    else:
        logs = (
            AccessLog.objects.filter(timestamp__date__gte=date_from, timestamp__date__lte=date_to)
            .select_related('member__user')
            .order_by('timestamp')
        )
        rows = [
            {
                'date': timezone.localtime(log.timestamp).strftime('%d/%m/%Y %H:%M'),
                'member': log.member.full_name,
                'detail': log.reason,
                'status': log.get_result_display(),
            }
            for log in logs
        ]
        totals = {
            'entries': len(rows),
            'granted': sum(1 for log in logs if log.result == AccessResult.GRANTED),
        }

    return Report(
        title=f'Asistencia del {date_from:%d/%m/%Y} al {date_to:%d/%m/%Y}',
        columns=[
            Column('date', 'Fecha'),
            Column('member', 'Socio'),
            Column('detail', 'Detalle'),
            Column('status', 'Estado'),
        ],
        rows=rows,
        totals=totals,
    )
