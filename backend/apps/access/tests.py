from django.apps import apps
from django.test import SimpleTestCase

from apps.access.apps import AccessConfig


class AccessAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(AccessConfig.name, 'apps.access')
        self.assertEqual(AccessConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('access')

        self.assertIsInstance(config, AccessConfig)
        self.assertEqual(config.name, 'apps.access')

    def test_app_declares_no_models_yet(self):
        self.assertEqual(list(apps.get_app_config('access').get_models()), [])


class AccessUrlConfTests(SimpleTestCase):
    def test_urlpatterns_is_importable_and_empty(self):
        from apps.access.urls import urlpatterns

        self.assertEqual(urlpatterns, [])


class AccessViewsTests(SimpleTestCase):
    def test_views_module_is_importable_and_declares_no_views(self):
        import apps.access.views as views

        self.assertEqual(
            [name for name in vars(views) if not name.startswith('__')],
            ['ModelViewSet'],
        )
