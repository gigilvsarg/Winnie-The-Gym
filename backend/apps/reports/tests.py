from datetime import date, datetime, time, timezone as dt_timezone
from decimal import Decimal
from io import BytesIO

from django.apps import apps
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from openpyxl import load_workbook
from rest_framework.test import APITestCase

from apps.access.models import AccessLog, AccessResult
from apps.classes.models import GymClass, Reservation, ReservationStatus, Weekday
from apps.members.models import Member
from apps.memberships.models import Payment, PaymentMethod, Plan, Subscription
from apps.reports.apps import ReportsConfig
from apps.reports.exporters import format_value, to_excel, to_pdf
from apps.reports.services import Column, Report, attendance_report, billing_report, overdue_report
from apps.users.models import Role, User


def build_fixtures():
    """Two members with one overdue charge, one collected charge and attendance data."""
    plan = Plan.objects.create(name='Mensual', price=Decimal('35000'), duration_days=30)
    other_plan = Plan.objects.create(name='Anual', price=Decimal('300000'), duration_days=365)

    debtor = Member.objects.create(
        user=User.objects.create_user('deudor@example.com', 'pw', first_name='Lu', last_name='P'),
        dni='30111222',
    )
    payer = Member.objects.create(
        user=User.objects.create_user('pagador@example.com', 'pw', first_name='Ana', last_name='G'),
        dni='30111223',
    )

    debtor_subscription = Subscription.objects.create(
        member=debtor, plan=plan, start_date=date(2026, 4, 1)
    )
    payer_subscription = Subscription.objects.create(
        member=payer, plan=other_plan, start_date=date(2026, 4, 1)
    )

    Payment.objects.create(
        subscription=debtor_subscription, amount=Decimal('35000'), due_date=date(2026, 4, 10)
    )
    Payment.objects.create(
        subscription=payer_subscription,
        amount=Decimal('300000'),
        due_date=date(2026, 4, 10),
        paid_at=date(2026, 4, 8),
        method=PaymentMethod.CARD,
    )

    gym_class = GymClass.objects.create(
        name='Spinning',
        weekday=Weekday.MONDAY,
        start_time=time(18, 0),
        end_time=time(19, 0),
        max_capacity=10,
    )
    Reservation.objects.create(
        gym_class=gym_class,
        member=debtor,
        date=date(2026, 5, 4),
        status=ReservationStatus.ATTENDED,
    )
    Reservation.objects.create(
        gym_class=gym_class, member=payer, date=date(2026, 5, 4), status=ReservationStatus.NO_SHOW
    )

    AccessLog.objects.create(
        member=debtor,
        timestamp=datetime(2026, 5, 4, 15, 0, tzinfo=dt_timezone.utc),
        result=AccessResult.GRANTED,
    )
    AccessLog.objects.create(
        member=payer,
        timestamp=datetime(2026, 5, 5, 15, 0, tzinfo=dt_timezone.utc),
        result=AccessResult.DENIED,
        reason='Cuota impaga',
    )

    return {'plan': plan, 'other_plan': other_plan, 'gym_class': gym_class}


class ReportsAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(ReportsConfig.name, 'apps.reports')
        self.assertEqual(ReportsConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_and_owns_no_models(self):
        config = apps.get_app_config('reports')

        self.assertIsInstance(config, ReportsConfig)
        self.assertEqual(list(config.get_models()), [])


class ReportStructureTests(SimpleTestCase):
    def test_as_table_projects_rows_in_column_order_and_tolerates_gaps(self):
        report = Report(
            title='T',
            columns=[Column('a', 'A'), Column('b', 'B')],
            rows=[{'b': 2, 'a': 1}, {'a': 3}],
        )

        self.assertEqual(report.headers, ['A', 'B'])
        self.assertEqual(report.as_table(), [[1, 2], [3, '']])


class OverdueReportTests(TestCase):
    def setUp(self):
        self.fixtures = build_fixtures()

    def test_lists_only_unpaid_charges_past_due(self):
        report = overdue_report(as_of=date(2026, 4, 20))

        self.assertEqual(len(report.rows), 1)
        self.assertEqual(report.rows[0]['member'], 'Lu P')
        self.assertEqual(report.rows[0]['days_overdue'], 10)
        self.assertEqual(report.totals, {'payments': 1, 'amount': Decimal('35000')})

    def test_charges_not_yet_due_are_excluded(self):
        report = overdue_report(as_of=date(2026, 4, 1))

        self.assertEqual(report.rows, [])
        self.assertEqual(report.totals['amount'], Decimal('0'))

    def test_can_be_filtered_by_plan(self):
        report = overdue_report(as_of=date(2026, 4, 20), plan_id=self.fixtures['other_plan'].pk)

        self.assertEqual(report.rows, [])


class BillingReportTests(TestCase):
    def setUp(self):
        self.fixtures = build_fixtures()

    def test_only_collected_payments_inside_the_range(self):
        report = billing_report(date(2026, 4, 1), date(2026, 4, 30))

        self.assertEqual([row['member'] for row in report.rows], ['Ana G'])
        self.assertEqual(report.rows[0]['method'], 'Tarjeta')
        self.assertEqual(report.totals, {'payments': 1, 'amount': Decimal('300000')})

    def test_range_outside_the_payment_returns_no_rows(self):
        report = billing_report(date(2026, 5, 1), date(2026, 5, 31))

        self.assertEqual(report.rows, [])
        self.assertEqual(report.totals['amount'], Decimal('0'))

    def test_can_be_filtered_by_plan(self):
        report = billing_report(
            date(2026, 4, 1), date(2026, 4, 30), plan_id=self.fixtures['plan'].pk
        )

        self.assertEqual(report.rows, [])


class AttendanceReportTests(TestCase):
    def setUp(self):
        self.fixtures = build_fixtures()

    def test_defaults_to_gym_entries(self):
        report = attendance_report(date(2026, 5, 1), date(2026, 5, 31))

        self.assertEqual([row['member'] for row in report.rows], ['Lu P', 'Ana G'])
        self.assertEqual(report.rows[1]['status'], 'Rechazado')
        self.assertEqual(report.totals, {'entries': 2, 'granted': 1})

    def test_entries_outside_the_range_are_excluded(self):
        report = attendance_report(date(2026, 5, 5), date(2026, 5, 31))

        self.assertEqual([row['member'] for row in report.rows], ['Ana G'])

    def test_filtering_by_class_reports_reservation_attendance(self):
        report = attendance_report(
            date(2026, 5, 1), date(2026, 5, 31), gym_class_id=self.fixtures['gym_class'].pk
        )

        self.assertEqual(len(report.rows), 2)
        self.assertEqual(report.rows[0]['detail'], 'Spinning')
        self.assertEqual(report.totals, {'reservations': 2, 'attended': 1})


class ExporterTests(TestCase):
    def setUp(self):
        build_fixtures()
        self.report = overdue_report(as_of=date(2026, 4, 20))

    def test_excel_contains_the_title_headers_rows_and_totals(self):
        sheet = load_workbook(BytesIO(to_excel(self.report))).active

        self.assertEqual(sheet['A1'].value, 'Morosidad al 20/04/2026')
        self.assertEqual(
            [cell.value for cell in sheet[3]],
            ['Socio', 'DNI', 'Plan', 'Importe', 'Vencimiento', 'Días de atraso'],
        )
        self.assertEqual(sheet.cell(row=4, column=1).value, 'Lu P')
        self.assertIn('payments', [sheet.cell(row=row, column=1).value for row in range(5, 9)])

    def test_pdf_is_a_pdf_document(self):
        content = to_pdf(self.report)

        self.assertTrue(content.startswith(b'%PDF'))
        self.assertGreater(len(content), 1000)

    def test_values_are_formatted_for_humans(self):
        self.assertEqual(format_value(datetime(2026, 5, 4, 9, 5)), '04/05/2026 09:05')
        self.assertEqual(format_value(date(2026, 5, 4)), '04/05/2026')
        self.assertEqual(format_value(Decimal('1234.5')), '1234.50')
        self.assertEqual(format_value(None), '')
        self.assertEqual(format_value(7), '7')

    def test_empty_reports_still_export(self):
        empty = overdue_report(as_of=date(2026, 4, 1))

        self.assertTrue(to_pdf(empty).startswith(b'%PDF'))
        self.assertGreater(len(to_excel(empty)), 0)


class ReportApiTests(APITestCase):
    def setUp(self):
        self.fixtures = build_fixtures()
        self.admin = User.objects.create_user('admin@example.com', 'pw', role=Role.ADMIN)
        self.member_user = User.objects.create_user('socio@example.com', 'pw')
        self.url = reverse('reports')

    def test_json_payload_describes_columns_rows_and_totals(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(
            self.url, {'type': 'facturacion', 'date_from': '2026-04-01', 'date_to': '2026-04-30'}
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['title'], 'Facturación del 01/04/2026 al 30/04/2026')
        self.assertEqual([column['key'] for column in payload['columns']][0], 'paid_at')
        self.assertEqual(payload['totals']['payments'], 1)

    def test_overdue_report_uses_date_to_as_the_cut_off(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(self.url, {'type': 'morosidad', 'date_to': '2026-04-20'})

        self.assertEqual(response.json()['rows'][0]['days_overdue'], 10)

    def test_attendance_report_accepts_a_class_filter(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(
            self.url,
            {
                'type': 'asistencia',
                'date_from': '2026-05-01',
                'date_to': '2026-05-31',
                'gym_class': self.fixtures['gym_class'].pk,
            },
        )

        self.assertEqual(response.json()['totals'], {'reservations': 2, 'attended': 1})

    def test_excel_export_returns_a_spreadsheet_attachment(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(
            self.url, {'type': 'morosidad', 'date_to': '2026-04-20', 'export': 'excel'}
        )

        self.assertEqual(
            response['Content-Type'],
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        self.assertEqual(
            response['Content-Disposition'], 'attachment; filename="morosidad.xlsx"'
        )

    def test_pdf_export_returns_a_pdf_attachment(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(
            self.url, {'type': 'asistencia', 'export': 'pdf', 'date_to': '2026-05-31'}
        )

        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertEqual(response['Content-Disposition'], 'attachment; filename="asistencia.pdf"')
        self.assertTrue(response.content.startswith(b'%PDF'))

    def test_unknown_report_type_is_rejected(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(self.url, {'type': 'ventas'})

        self.assertEqual(response.status_code, 400)
        self.assertIn('type', response.json())

    def test_inverted_date_range_is_rejected(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(
            self.url, {'type': 'facturacion', 'date_from': '2026-05-01', 'date_to': '2026-04-01'}
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('date_from', response.json())

    def test_dates_default_to_the_last_thirty_days(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(self.url, {'type': 'facturacion'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['rows'], [])

    def test_non_admins_cannot_access_reports(self):
        self.client.force_authenticate(self.member_user)

        self.assertEqual(self.client.get(self.url, {'type': 'morosidad'}).status_code, 403)

    def test_anonymous_users_are_rejected(self):
        self.assertEqual(self.client.get(self.url, {'type': 'morosidad'}).status_code, 401)
