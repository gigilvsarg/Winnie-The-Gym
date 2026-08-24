from django.apps import apps
from django.test import SimpleTestCase

from apps.memberships.apps import MembershipsConfig


class MembershipsAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(MembershipsConfig.name, 'apps.memberships')
        self.assertEqual(MembershipsConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('memberships')

        self.assertIsInstance(config, MembershipsConfig)
        self.assertEqual(config.name, 'apps.memberships')

    def test_app_declares_no_models_yet(self):
        self.assertEqual(list(apps.get_app_config('memberships').get_models()), [])


class MembershipsUrlConfTests(SimpleTestCase):
    def test_urlpatterns_is_importable_and_empty(self):
        from apps.memberships.urls import urlpatterns

        self.assertEqual(urlpatterns, [])


class MembershipsViewsTests(SimpleTestCase):
    def test_views_module_is_importable_and_declares_no_views(self):
        import apps.memberships.views as views

        self.assertEqual(
            [name for name in vars(views) if not name.startswith('__')],
            ['ModelViewSet'],
        )
