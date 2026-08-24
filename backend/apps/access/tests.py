from datetime import datetime, timezone as dt_timezone

from django.apps import apps
from django.test import SimpleTestCase, TestCase

from apps.access import urls as access_urls
from apps.access.apps import AccessConfig
from apps.access.models import AccessLog, AccessResult
from apps.members.models import Member
from apps.users.models import User


class AccessAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(AccessConfig.name, 'apps.access')
        self.assertEqual(AccessConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('access')

        self.assertIsInstance(config, AccessConfig)
        self.assertEqual([model.__name__ for model in config.get_models()], ['AccessLog'])


class AccessUrlConfTests(SimpleTestCase):
    def test_the_app_exposes_no_endpoints_yet(self):
        self.assertEqual(access_urls.urlpatterns, [])


class AccessLogTests(TestCase):
    def setUp(self):
        user = User.objects.create_user('socio@example.com', 'pw', first_name='Lu', last_name='P')
        self.member = Member.objects.create(user=user, dni='30111222')

    def _log(self, result, reason=''):
        return AccessLog.objects.create(
            member=self.member,
            timestamp=datetime(2026, 5, 4, 12, 0, tzinfo=dt_timezone.utc),
            result=result,
            reason=reason,
        )

    def test_was_granted(self):
        self.assertTrue(self._log(AccessResult.GRANTED).was_granted)
        self.assertFalse(self._log(AccessResult.DENIED, 'Cuota impaga').was_granted)

    def test_str_includes_member_and_result(self):
        log = self._log(AccessResult.DENIED, 'Cuota impaga')

        self.assertIn('Lu P (30111222)', str(log))
        self.assertIn('Rechazado', str(log))

    def test_logs_are_ordered_from_newest_to_oldest(self):
        older = self._log(AccessResult.GRANTED)
        newer = AccessLog.objects.create(
            member=self.member,
            timestamp=datetime(2026, 5, 5, 12, 0, tzinfo=dt_timezone.utc),
            result=AccessResult.GRANTED,
        )

        self.assertEqual(list(AccessLog.objects.all()), [newer, older])
