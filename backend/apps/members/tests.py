from django.apps import apps
from django.test import SimpleTestCase

from apps.members.apps import MembersConfig


class MembersAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(MembersConfig.name, 'apps.members')
        self.assertEqual(MembersConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('members')

        self.assertIsInstance(config, MembersConfig)
        self.assertEqual(config.name, 'apps.members')

    def test_app_declares_no_models_yet(self):
        self.assertEqual(list(apps.get_app_config('members').get_models()), [])


class MembersUrlConfTests(SimpleTestCase):
    def test_urlpatterns_is_importable_and_empty(self):
        from apps.members.urls import urlpatterns

        self.assertEqual(urlpatterns, [])


class MembersViewsTests(SimpleTestCase):
    def test_views_module_is_importable_and_declares_no_views(self):
        import apps.members.views as views

        self.assertEqual(
            [name for name in vars(views) if not name.startswith('__')],
            ['ModelViewSet'],
        )
