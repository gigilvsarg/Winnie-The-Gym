from datetime import date
from decimal import Decimal

from django.apps import apps
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.members.models import Member
from apps.memberships.apps import MembershipsConfig
from apps.memberships.models import Payment, Plan, Subscription, SubscriptionStatus
from apps.users.models import Role, User


class MembershipsAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(MembershipsConfig.name, 'apps.memberships')
        self.assertEqual(MembershipsConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_its_models(self):
        config = apps.get_app_config('memberships')

        self.assertIsInstance(config, MembershipsConfig)
        self.assertEqual(
            sorted(model.__name__ for model in config.get_models()),
            ['Payment', 'Plan', 'Subscription'],
        )


class PlanModelTests(TestCase):
    def test_str_is_the_name(self):
        self.assertEqual(str(Plan(name='Full')), 'Full')

    def test_monthly_price_normalises_to_thirty_days(self):
        quarterly = Plan(name='Trimestral', price=Decimal('90000'), duration_days=90)
        monthly = Plan(name='Mensual', price=Decimal('35000'), duration_days=30)

        self.assertEqual(quarterly.monthly_price, Decimal('30000.00'))
        self.assertEqual(monthly.monthly_price, Decimal('35000.00'))


class SubscriptionModelTests(TestCase):
    def setUp(self):
        self.plan = Plan.objects.create(name='Mensual', price=Decimal('35000'), duration_days=30)
        user = User.objects.create_user('socio@example.com', 'pw', first_name='Lu', last_name='P')
        self.member = Member.objects.create(user=user, dni='30111222')

    def test_end_date_is_derived_from_the_plan_duration(self):
        subscription = Subscription.objects.create(
            member=self.member, plan=self.plan, start_date=date(2026, 5, 1)
        )

        self.assertEqual(subscription.end_date, date(2026, 5, 31))

    def test_explicit_end_date_is_kept(self):
        subscription = Subscription.objects.create(
            member=self.member,
            plan=self.plan,
            start_date=date(2026, 5, 1),
            end_date=date(2026, 6, 15),
        )

        self.assertEqual(subscription.end_date, date(2026, 6, 15))

    def test_end_date_must_be_after_the_start(self):
        subscription = Subscription(
            member=self.member,
            plan=self.plan,
            start_date=date(2026, 5, 10),
            end_date=date(2026, 5, 1),
        )

        with self.assertRaises(ValidationError):
            subscription.full_clean()

    def test_is_current_only_inside_the_range_and_while_active(self):
        subscription = Subscription.objects.create(
            member=self.member, plan=self.plan, start_date=date(2026, 5, 1)
        )

        self.assertTrue(subscription.is_current(date(2026, 5, 15)))
        self.assertFalse(subscription.is_current(date(2026, 4, 30)))
        self.assertFalse(subscription.is_current(date(2026, 6, 1)))

        subscription.status = SubscriptionStatus.CANCELLED
        self.assertFalse(subscription.is_current(date(2026, 5, 15)))

    def test_str_includes_member_and_plan(self):
        subscription = Subscription.objects.create(
            member=self.member, plan=self.plan, start_date=date(2026, 5, 1)
        )

        self.assertEqual(str(subscription), 'Lu P (30111222) · Mensual')


class PaymentModelTests(TestCase):
    def setUp(self):
        plan = Plan.objects.create(name='Mensual', price=Decimal('35000'), duration_days=30)
        user = User.objects.create_user('socio@example.com', 'pw', first_name='Lu', last_name='P')
        member = Member.objects.create(user=user, dni='30111222')
        self.subscription = Subscription.objects.create(
            member=member, plan=plan, start_date=date(2026, 5, 1)
        )

    def _payment(self, due_date, paid_at=None):
        return Payment.objects.create(
            subscription=self.subscription,
            amount=Decimal('35000'),
            due_date=due_date,
            paid_at=paid_at,
        )

    def test_is_paid(self):
        self.assertFalse(self._payment(date(2026, 5, 10)).is_paid)
        self.assertTrue(self._payment(date(2026, 5, 10), date(2026, 5, 9)).is_paid)

    def test_overdue_and_days_overdue(self):
        pending = self._payment(date(2026, 5, 10))

        self.assertTrue(pending.is_overdue(date(2026, 5, 20)))
        self.assertEqual(pending.days_overdue(date(2026, 5, 20)), 10)
        self.assertFalse(pending.is_overdue(date(2026, 5, 10)))
        self.assertEqual(pending.days_overdue(date(2026, 5, 10)), 0)

    def test_paid_payments_are_never_overdue(self):
        paid = self._payment(date(2026, 5, 10), paid_at=date(2026, 5, 12))

        self.assertFalse(paid.is_overdue(date(2026, 6, 1)))
        self.assertEqual(paid.days_overdue(date(2026, 6, 1)), 0)

    def test_str_includes_member_and_amount(self):
        payment = self._payment(date(2026, 5, 10))

        self.assertEqual(str(payment), 'Lu P (30111222) · 35000.00')


class PlanApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user('admin@example.com', 'pw', role=Role.ADMIN)
        self.member_user = User.objects.create_user('socio@example.com', 'pw')
        self.plan = Plan.objects.create(name='Mensual', price=Decimal('35000'), duration_days=30)
        self.list_url = reverse('plan-list')
        self.detail_url = reverse('plan-detail', args=[self.plan.pk])

    def _valid_payload(self, **overrides):
        payload = {
            'name': '  Anual  ',
            'description': 'Acceso total',
            'price': '300000.00',
            'duration_days': 365,
            'weekly_class_credits': 5,
            'is_active': True,
        }
        payload.update(overrides)
        return payload

    def test_admin_can_list_plans_with_derived_fields(self):
        self.client.force_authenticate(self.admin)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]['name'], 'Mensual')
        self.assertEqual(response.json()[0]['monthly_price'], '35000.00')
        self.assertEqual(response.json()[0]['active_subscriptions'], 0)

    def test_admin_can_create_a_plan_and_the_name_is_trimmed(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post(self.list_url, self._valid_payload(), format='json')

        self.assertEqual(response.status_code, 201)
        self.assertTrue(Plan.objects.filter(name='Anual').exists())

    def test_admin_can_update_and_delete_a_plan(self):
        self.client.force_authenticate(self.admin)

        patched = self.client.patch(self.detail_url, {'price': '40000.00'}, format='json')
        self.plan.refresh_from_db()

        self.assertEqual(patched.status_code, 200)
        self.assertEqual(self.plan.price, Decimal('40000.00'))

        deleted = self.client.delete(self.detail_url)

        self.assertEqual(deleted.status_code, 204)
        self.assertFalse(Plan.objects.filter(pk=self.plan.pk).exists())

    def test_price_must_be_positive(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post(self.list_url, self._valid_payload(price='0'), format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('price', response.json())

    def test_plans_with_subscriptions_cannot_be_deleted(self):
        member = Member.objects.create(user=self.member_user, dni='30111222')
        Subscription.objects.create(member=member, plan=self.plan, start_date=date(2026, 5, 1))
        self.client.force_authenticate(self.admin)

        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, 400)
        self.assertTrue(Plan.objects.filter(pk=self.plan.pk).exists())

    def test_active_subscriptions_counter_only_counts_active_ones(self):
        member = Member.objects.create(user=self.member_user, dni='30111222')
        Subscription.objects.create(member=member, plan=self.plan, start_date=date(2026, 5, 1))
        Subscription.objects.create(
            member=member,
            plan=self.plan,
            start_date=date(2026, 1, 1),
            status=SubscriptionStatus.EXPIRED,
        )
        self.client.force_authenticate(self.admin)

        response = self.client.get(self.detail_url)

        self.assertEqual(response.json()['active_subscriptions'], 1)

    def test_filters_by_status_and_name(self):
        Plan.objects.create(
            name='Promo verano', price=Decimal('10000'), duration_days=30, is_active=False
        )
        self.client.force_authenticate(self.admin)

        actives = self.client.get(self.list_url, {'is_active': 'true'})
        searched = self.client.get(self.list_url, {'search': 'promo'})

        self.assertEqual([plan['name'] for plan in actives.json()], ['Mensual'])
        self.assertEqual([plan['name'] for plan in searched.json()], ['Promo verano'])

    def test_members_can_read_but_not_write(self):
        self.client.force_authenticate(self.member_user)

        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(
            self.client.post(self.list_url, self._valid_payload(), format='json').status_code, 403
        )
        self.assertEqual(self.client.delete(self.detail_url).status_code, 403)

    def test_anonymous_users_are_rejected(self):
        self.assertEqual(self.client.get(self.list_url).status_code, 401)
