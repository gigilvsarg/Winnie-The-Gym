import importlib
import os
import sys
from unittest import mock

from django.test import SimpleTestCase

REQUIRED_ENV = {
    'SECRET_KEY': 'module-load-secret',
    'DB_NAME': 'winnie_gym_db',
    'DB_USER': 'postgres',
    'DB_PASSWORD': 'postgres',
    'DB_HOST': 'db',
}


def load_settings_module(name, extra_env=None):
    env = dict(REQUIRED_ENV, **(extra_env or {}))
    sys.modules.pop(name, None)
    with mock.patch.dict(os.environ, env):
        return importlib.import_module(name)


class DevelopmentSettingsTests(SimpleTestCase):
    def test_debug_is_enabled(self):
        module = load_settings_module('core.settings.development')

        self.assertTrue(module.DEBUG)

    def test_allows_local_and_docker_hosts(self):
        module = load_settings_module('core.settings.development')

        self.assertEqual(module.ALLOWED_HOSTS, ['localhost', '127.0.0.1', 'backend'])

    def test_cors_allows_the_vite_dev_server(self):
        module = load_settings_module('core.settings.development')

        self.assertEqual(
            module.CORS_ALLOWED_ORIGINS,
            ['http://localhost:5173', 'http://frontend:5173'],
        )


class ProductionSettingsTests(SimpleTestCase):
    env = {
        'ALLOWED_HOSTS': 'winnie.example.com, api.winnie.example.com',
        'CORS_ALLOWED_ORIGINS': 'https://winnie.example.com,https://app.winnie.example.com',
    }

    def test_debug_is_disabled(self):
        module = load_settings_module('core.settings.production', self.env)

        self.assertFalse(module.DEBUG)

    def test_allowed_hosts_are_parsed_and_stripped(self):
        module = load_settings_module('core.settings.production', self.env)

        self.assertEqual(
            module.ALLOWED_HOSTS,
            ['winnie.example.com', 'api.winnie.example.com'],
        )

    def test_cors_origins_are_parsed_from_the_environment(self):
        module = load_settings_module('core.settings.production', self.env)

        self.assertEqual(
            module.CORS_ALLOWED_ORIGINS,
            ['https://winnie.example.com', 'https://app.winnie.example.com'],
        )

    def test_static_root_is_the_staticfiles_directory(self):
        module = load_settings_module('core.settings.production', self.env)

        self.assertEqual(module.STATIC_ROOT, module.BASE_DIR / 'staticfiles')
