import os

from django.test import SimpleTestCase


class AsgiApplicationTests(SimpleTestCase):
    def test_exposes_http_and_websocket_protocols(self):
        from core.asgi import application

        self.assertEqual(set(application.application_mapping), {'http', 'websocket'})

    def test_defaults_the_settings_module(self):
        import core.asgi  # noqa: F401

        self.assertTrue(os.environ['DJANGO_SETTINGS_MODULE'].startswith('core.settings.'))


class WsgiApplicationTests(SimpleTestCase):
    def test_exposes_a_callable_application(self):
        from core.wsgi import application

        self.assertTrue(callable(application))
