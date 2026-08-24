from datetime import date

from django.apps import apps
from django.db.utils import IntegrityError
from django.test import SimpleTestCase, TestCase

from apps.members import urls as members_urls
from apps.members.apps import MembersConfig
from apps.members.models import Member
from apps.users.models import User


class MembersAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(MembersConfig.name, 'apps.members')
        self.assertEqual(MembersConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('members')

        self.assertIsInstance(config, MembersConfig)
        self.assertEqual([model.__name__ for model in config.get_models()], ['Member'])


class MembersUrlConfTests(SimpleTestCase):
    def test_the_app_exposes_no_endpoints_yet(self):
        self.assertEqual(members_urls.urlpatterns, [])


class MemberModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            'socio@example.com', 'pw', first_name='Lu', last_name='Pérez'
        )

    def test_full_name_falls_back_to_email(self):
        member = Member.objects.create(user=self.user, dni='30111222')
        anonymous = Member.objects.create(
            user=User.objects.create_user('sin@example.com', 'pw'), dni='30111223'
        )

        self.assertEqual(member.full_name, 'Lu Pérez')
        self.assertEqual(anonymous.full_name, 'sin@example.com')

    def test_str_includes_name_and_dni(self):
        member = Member.objects.create(user=self.user, dni='30111222')

        self.assertEqual(str(member), 'Lu Pérez (30111222)')

    def test_dni_is_unique(self):
        Member.objects.create(user=self.user, dni='30111222')

        with self.assertRaises(IntegrityError):
            Member.objects.create(
                user=User.objects.create_user('otro@example.com', 'pw'), dni='30111222'
            )

    def test_medical_certificate_validity(self):
        member = Member.objects.create(
            user=self.user, dni='30111222', medical_certificate_expires_at=date(2026, 5, 10)
        )

        self.assertTrue(member.has_valid_medical_certificate(date(2026, 5, 1)))
        self.assertTrue(member.has_valid_medical_certificate(date(2026, 5, 10)))
        self.assertFalse(member.has_valid_medical_certificate(date(2026, 5, 11)))

    def test_member_without_certificate_is_not_valid(self):
        member = Member.objects.create(user=self.user, dni='30111222')

        self.assertFalse(member.has_valid_medical_certificate(date(2026, 5, 1)))
