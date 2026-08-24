from datetime import date, time, timedelta

from django.apps import apps
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.classes.apps import ClassesConfig
from apps.classes.models import GymClass, Reservation, ReservationStatus, Weekday
from apps.members.models import Member
from apps.users.models import Role, User


def next_occurrence(weekday):
    today = timezone.localdate()
    return today + timedelta(days=(weekday - today.weekday()) % 7)


class ClassesAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(ClassesConfig.name, 'apps.classes')
        self.assertEqual(ClassesConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_its_models(self):
        config = apps.get_app_config('classes')

        self.assertIsInstance(config, ClassesConfig)
        self.assertEqual(
            sorted(model.__name__ for model in config.get_models()), ['GymClass', 'Reservation']
        )


class GymClassModelTests(TestCase):
    def setUp(self):
        self.gym_class = GymClass.objects.create(
            name='Spinning',
            weekday=Weekday.MONDAY,
            start_time=time(18, 0),
            end_time=time(19, 0),
            max_capacity=2,
        )
        user = User.objects.create_user('socio@example.com', 'pw', first_name='Lu', last_name='P')
        self.member = Member.objects.create(user=user, dni='30111222')

    def test_str_shows_weekday_and_time(self):
        self.assertEqual(str(self.gym_class), 'Spinning · Lunes 18:00')

    def test_end_time_must_be_after_the_start(self):
        self.gym_class.end_time = time(17, 0)

        with self.assertRaises(ValidationError):
            self.gym_class.full_clean()

    def test_capacity_accounting_ignores_cancelled_reservations(self):
        on_date = date(2026, 5, 4)
        Reservation.objects.create(gym_class=self.gym_class, member=self.member, date=on_date)

        self.assertEqual(self.gym_class.booked_slots(on_date), 1)
        self.assertEqual(self.gym_class.available_slots(on_date), 1)
        self.assertFalse(self.gym_class.is_full(on_date))

        other = Member.objects.create(
            user=User.objects.create_user('otro@example.com', 'pw'), dni='30111223'
        )
        booking = Reservation.objects.create(
            gym_class=self.gym_class, member=other, date=on_date
        )

        self.assertTrue(self.gym_class.is_full(on_date))

        booking.status = ReservationStatus.CANCELLED
        booking.save()

        self.assertEqual(self.gym_class.available_slots(on_date), 1)

    def test_available_slots_never_goes_negative(self):
        on_date = date(2026, 5, 4)
        Reservation.objects.create(gym_class=self.gym_class, member=self.member, date=on_date)
        self.gym_class.max_capacity = 0

        self.assertEqual(self.gym_class.available_slots(on_date), 0)

    def test_reservation_date_must_match_the_class_weekday(self):
        reservation = Reservation(
            gym_class=self.gym_class, member=self.member, date=date(2026, 5, 5)
        )

        with self.assertRaises(ValidationError):
            reservation.full_clean()

    def test_reservation_str(self):
        reservation = Reservation.objects.create(
            gym_class=self.gym_class, member=self.member, date=date(2026, 5, 4)
        )

        self.assertEqual(str(reservation), 'Lu P (30111222) · Spinning · 04/05/2026')


class GymClassApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user('admin@example.com', 'pw', role=Role.ADMIN)
        self.member_user = User.objects.create_user('socio@example.com', 'pw')
        self.gym_class = GymClass.objects.create(
            name='Spinning',
            weekday=Weekday.MONDAY,
            start_time=time(18, 0),
            end_time=time(19, 0),
            max_capacity=10,
        )
        self.list_url = reverse('gymclass-list')
        self.detail_url = reverse('gymclass-detail', args=[self.gym_class.pk])

    def _valid_payload(self, **overrides):
        payload = {
            'name': 'Funcional',
            'description': 'Entrenamiento funcional',
            'instructor': 'Ana',
            'weekday': Weekday.WEDNESDAY,
            'start_time': '10:00',
            'end_time': '11:00',
            'max_capacity': 15,
            'is_active': True,
        }
        payload.update(overrides)
        return payload

    def test_admin_can_create_a_class(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post(self.list_url, self._valid_payload(), format='json')

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['weekday_display'], 'Miércoles')
        self.assertEqual(response.json()['available_slots'], 15)

    def test_listing_reports_capacity_for_the_next_session(self):
        member = Member.objects.create(user=self.member_user, dni='30111222')
        Reservation.objects.create(
            gym_class=self.gym_class, member=member, date=next_occurrence(Weekday.MONDAY)
        )
        self.client.force_authenticate(self.admin)

        response = self.client.get(self.detail_url)

        self.assertEqual(response.json()['booked_slots'], 1)
        self.assertEqual(response.json()['available_slots'], 9)

    def test_schedule_is_validated(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post(
            self.list_url,
            self._valid_payload(start_time='11:00', end_time='10:00'),
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('end_time', response.json())

    def test_capacity_cannot_drop_below_existing_bookings(self):
        on_date = next_occurrence(Weekday.MONDAY)
        for index in range(2):
            member = Member.objects.create(
                user=User.objects.create_user(f'socio{index}@example.com', 'pw'),
                dni=f'3011122{index}',
            )
            Reservation.objects.create(gym_class=self.gym_class, member=member, date=on_date)
        self.client.force_authenticate(self.admin)

        response = self.client.patch(self.detail_url, {'max_capacity': 1}, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('max_capacity', response.json())

    def test_capacity_below_one_is_rejected(self):
        self.client.force_authenticate(self.admin)

        response = self.client.patch(self.detail_url, {'max_capacity': 0}, format='json')

        self.assertEqual(response.status_code, 400)

    def test_admin_can_update_and_delete_a_class(self):
        self.client.force_authenticate(self.admin)

        patched = self.client.patch(self.detail_url, {'max_capacity': 20}, format='json')
        self.gym_class.refresh_from_db()

        self.assertEqual(patched.status_code, 200)
        self.assertEqual(self.gym_class.max_capacity, 20)
        self.assertEqual(self.client.delete(self.detail_url).status_code, 204)

    def test_classes_with_live_bookings_cannot_be_deleted(self):
        member = Member.objects.create(user=self.member_user, dni='30111222')
        Reservation.objects.create(
            gym_class=self.gym_class, member=member, date=next_occurrence(Weekday.MONDAY)
        )
        self.client.force_authenticate(self.admin)

        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, 400)
        self.assertTrue(GymClass.objects.filter(pk=self.gym_class.pk).exists())

    def test_filters_by_weekday_status_and_name(self):
        GymClass.objects.create(
            name='Yoga',
            weekday=Weekday.FRIDAY,
            start_time=time(9, 0),
            end_time=time(10, 0),
            max_capacity=8,
            is_active=False,
        )
        self.client.force_authenticate(self.admin)

        by_weekday = self.client.get(self.list_url, {'weekday': str(int(Weekday.FRIDAY))})
        by_status = self.client.get(self.list_url, {'is_active': 'false'})
        by_name = self.client.get(self.list_url, {'search': 'spin'})
        ignored_filter = self.client.get(self.list_url, {'weekday': 'lunes'})

        self.assertEqual([item['name'] for item in by_weekday.json()], ['Yoga'])
        self.assertEqual([item['name'] for item in by_status.json()], ['Yoga'])
        self.assertEqual([item['name'] for item in by_name.json()], ['Spinning'])
        self.assertEqual(len(ignored_filter.json()), 2)

    def test_members_can_read_but_not_write(self):
        self.client.force_authenticate(self.member_user)

        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(
            self.client.post(self.list_url, self._valid_payload(), format='json').status_code, 403
        )

    def test_anonymous_users_are_rejected(self):
        self.assertEqual(self.client.get(self.list_url).status_code, 401)
