from django.apps import apps
from django.test import SimpleTestCase

from apps.classes.apps import ClassesConfig


class ClassesAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(ClassesConfig.name, 'apps.classes')
        self.assertEqual(ClassesConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('classes')

        self.assertIsInstance(config, ClassesConfig)
        self.assertEqual(config.name, 'apps.classes')

    def test_app_declares_no_models_yet(self):
        self.assertEqual(list(apps.get_app_config('classes').get_models()), [])


class ClassesUrlConfTests(SimpleTestCase):
    def test_urlpatterns_is_importable_and_empty(self):
        from apps.classes.urls import urlpatterns

        self.assertEqual(urlpatterns, [])


class ClassesViewsTests(SimpleTestCase):
    def test_views_module_is_importable_and_declares_no_views(self):
        import apps.classes.views as views

        self.assertEqual(
            [name for name in vars(views) if not name.startswith('__')],
            ['ModelViewSet'],
        )
