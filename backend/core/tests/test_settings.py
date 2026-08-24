from datetime import timedelta

from django.conf import settings
from django.test import SimpleTestCase


class InstalledAppsTests(SimpleTestCase):
    def test_project_apps_are_installed(self):
        for app in [
            'apps.users',
            'apps.members',
            'apps.memberships',
            'apps.classes',
            'apps.access',
            'apps.reports',
        ]:
            self.assertIn(app, settings.INSTALLED_APPS)

    def test_channels_is_loaded_before_django_contrib_staticfiles(self):
        self.assertLess(
            settings.INSTALLED_APPS.index('channels'),
            settings.INSTALLED_APPS.index('django.contrib.staticfiles'),
        )

    def test_social_auth_apps_are_installed(self):
        for app in [
            'allauth',
            'allauth.account',
            'allauth.socialaccount',
            'allauth.socialaccount.providers.google',
            'dj_rest_auth',
            'dj_rest_auth.registration',
        ]:
            self.assertIn(app, settings.INSTALLED_APPS)


class MiddlewareTests(SimpleTestCase):
    def test_cors_middleware_precedes_common_middleware(self):
        self.assertLess(
            settings.MIDDLEWARE.index('corsheaders.middleware.CorsMiddleware'),
            settings.MIDDLEWARE.index('django.middleware.common.CommonMiddleware'),
        )

    def test_allauth_account_middleware_is_enabled(self):
        self.assertIn('allauth.account.middleware.AccountMiddleware', settings.MIDDLEWARE)


class RestFrameworkSettingsTests(SimpleTestCase):
    def test_jwt_is_the_default_authentication_class(self):
        self.assertEqual(
            settings.REST_FRAMEWORK['DEFAULT_AUTHENTICATION_CLASSES'],
            ('rest_framework_simplejwt.authentication.JWTAuthentication',),
        )

    def test_endpoints_require_authentication_by_default(self):
        self.assertEqual(
            settings.REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'],
            ('rest_framework.permissions.IsAuthenticated',),
        )

    def test_rest_auth_uses_jwt_without_httponly_cookies(self):
        self.assertTrue(settings.REST_AUTH['USE_JWT'])
        self.assertFalse(settings.REST_AUTH['JWT_AUTH_HTTPONLY'])

    def test_access_tokens_outlive_a_backoffice_session(self):
        """The SimpleJWT default of 5 minutes logs admins out mid-form."""
        self.assertGreaterEqual(
            settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'], timedelta(hours=1)
        )
        self.assertGreater(
            settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'],
            settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'],
        )


class AccountSettingsTests(SimpleTestCase):
    def test_authentication_is_email_based(self):
        self.assertEqual(settings.ACCOUNT_AUTHENTICATION_METHOD, 'email')
        self.assertTrue(settings.ACCOUNT_EMAIL_REQUIRED)
        self.assertTrue(settings.ACCOUNT_UNIQUE_EMAIL)
        self.assertFalse(settings.ACCOUNT_USERNAME_REQUIRED)

    def test_email_verification_is_disabled(self):
        self.assertEqual(settings.ACCOUNT_EMAIL_VERIFICATION, 'none')


class LocalizationTests(SimpleTestCase):
    def test_locale_is_argentina(self):
        self.assertEqual(settings.LANGUAGE_CODE, 'es-ar')
        self.assertEqual(settings.TIME_ZONE, 'America/Argentina/Buenos_Aires')
        self.assertTrue(settings.USE_TZ)
        self.assertTrue(settings.USE_I18N)


class PathSettingsTests(SimpleTestCase):
    def test_base_dir_points_at_the_backend_root(self):
        self.assertTrue((settings.BASE_DIR / 'manage.py').exists())

    def test_media_root_is_inside_base_dir(self):
        self.assertEqual(settings.MEDIA_ROOT, settings.BASE_DIR / 'media')
        self.assertEqual(settings.MEDIA_URL, '/media/')


class InfrastructureSettingsTests(SimpleTestCase):
    def test_mongodb_settings_have_uri_and_database_name(self):
        self.assertIn('URI', settings.MONGODB)
        self.assertTrue(settings.MONGODB['DB_NAME'])

    def test_asgi_application_is_configured_for_channels(self):
        self.assertEqual(settings.ASGI_APPLICATION, 'core.asgi.application')
        self.assertEqual(settings.WSGI_APPLICATION, 'core.wsgi.application')

    def test_channel_layer_backend_is_configured(self):
        self.assertIn('BACKEND', settings.CHANNEL_LAYERS['default'])

    def test_default_auto_field_is_big_auto_field(self):
        self.assertEqual(settings.DEFAULT_AUTO_FIELD, 'django.db.models.BigAutoField')

    def test_site_id_is_set_for_allauth(self):
        self.assertEqual(settings.SITE_ID, 1)


class PasswordValidatorTests(SimpleTestCase):
    def test_all_default_validators_are_enabled(self):
        names = {validator['NAME'] for validator in settings.AUTH_PASSWORD_VALIDATORS}

        self.assertEqual(
            names,
            {
                'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
                'django.contrib.auth.password_validation.MinimumLengthValidator',
                'django.contrib.auth.password_validation.CommonPasswordValidator',
                'django.contrib.auth.password_validation.NumericPasswordValidator',
            },
        )
