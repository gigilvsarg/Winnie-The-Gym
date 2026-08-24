import json

from django.test import RequestFactory, TestCase
from django.urls import resolve, reverse

import core.urls
from core.urls import health


class HealthViewTests(TestCase):
    def test_returns_expected_payload(self):
        response = health(RequestFactory().get('/api/health/'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(
            json.loads(response.content),
            {
                'status': 'ok',
                'service': 'winnie-the-gym-api',
                'version': '0.1.0',
            },
        )

    def test_is_reachable_without_authentication(self):
        response = self.client.get('/api/health/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content)['status'], 'ok')

    def test_url_resolves_to_health_view(self):
        self.assertIs(resolve('/api/health/').func, health)


class RootUrlConfTests(TestCase):
    def test_admin_urls_are_mounted(self):
        self.assertEqual(reverse('admin:index'), '/admin/')

    def test_auth_urls_are_mounted(self):
        self.assertEqual(reverse('rest_login'), '/api/auth/login/')
        self.assertEqual(reverse('rest_register'), '/api/auth/registration/')

    def test_media_files_are_not_served_when_debug_is_off(self):
        media_routes = [
            pattern
            for pattern in core.urls.urlpatterns
            if str(pattern.pattern).startswith('media')
        ]

        self.assertEqual(media_routes, [])
