from django.apps import apps
from django.test import SimpleTestCase

from apps.users.apps import UsersConfig


class UsersAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(UsersConfig.name, 'apps.users')
        self.assertEqual(UsersConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('users')

        self.assertIsInstance(config, UsersConfig)
        self.assertEqual(config.name, 'apps.users')

    def test_app_declares_no_models_yet(self):
        self.assertEqual(list(apps.get_app_config('users').get_models()), [])


class UsersUrlConfTests(SimpleTestCase):
    def test_urlpatterns_is_importable_and_empty(self):
        from apps.users.urls import urlpatterns

        self.assertEqual(urlpatterns, [])


class UsersViewsTests(SimpleTestCase):
    def test_views_module_is_importable_and_declares_no_views(self):
        import apps.users.views as views

        self.assertEqual(
            [name for name in vars(views) if not name.startswith('__')],
            ['render'],
        )
