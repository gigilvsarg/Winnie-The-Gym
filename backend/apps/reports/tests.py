from django.apps import apps
from django.test import SimpleTestCase

from apps.reports.apps import ReportsConfig


class ReportsAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(ReportsConfig.name, 'apps.reports')
        self.assertEqual(ReportsConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('reports')

        self.assertIsInstance(config, ReportsConfig)
        self.assertEqual(config.name, 'apps.reports')

    def test_app_declares_no_models_yet(self):
        self.assertEqual(list(apps.get_app_config('reports').get_models()), [])


class ReportsUrlConfTests(SimpleTestCase):
    def test_urlpatterns_is_importable_and_empty(self):
        from apps.reports.urls import urlpatterns

        self.assertEqual(urlpatterns, [])


class ReportsViewsTests(SimpleTestCase):
    def test_views_module_is_importable_and_declares_no_views(self):
        import apps.reports.views as views

        self.assertEqual(
            [name for name in vars(views) if not name.startswith('__')],
            ['ModelViewSet'],
        )
