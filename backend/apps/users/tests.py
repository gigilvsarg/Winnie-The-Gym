from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from rest_framework.test import APIRequestFactory, APITestCase

from apps.users.apps import UsersConfig
from apps.users.models import Role, User
from apps.users.permissions import IsGymAdmin, IsGymAdminOrReadOnly


class UsersAppConfigTests(SimpleTestCase):
    def test_app_config_metadata(self):
        self.assertEqual(UsersConfig.name, 'apps.users')
        self.assertEqual(UsersConfig.default_auto_field, 'django.db.models.BigAutoField')

    def test_app_is_registered_with_the_expected_label(self):
        config = apps.get_app_config('users')

        self.assertIsInstance(config, UsersConfig)
        self.assertEqual(config.name, 'apps.users')

    def test_user_is_the_project_auth_model(self):
        self.assertIs(get_user_model(), User)


class UserManagerTests(TestCase):
    def test_create_user_normalises_email_and_defaults_to_member(self):
        user = User.objects.create_user(email='Socio@Example.COM', password='pw')

        self.assertEqual(user.email, 'Socio@example.com')
        self.assertEqual(user.role, Role.MEMBER)
        self.assertTrue(user.check_password('pw'))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_user_requires_an_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email='', password='pw')

    def test_create_superuser_is_an_admin(self):
        user = User.objects.create_superuser(email='admin@example.com', password='pw')

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.role, Role.ADMIN)

    def test_create_superuser_rejects_downgraded_flags(self):
        with self.assertRaises(ValueError):
            User.objects.create_superuser('a@example.com', 'pw', is_staff=False)
        with self.assertRaises(ValueError):
            User.objects.create_superuser('b@example.com', 'pw', is_superuser=False)


class UserModelTests(TestCase):
    def test_str_is_the_email_and_username_field_is_email(self):
        user = User.objects.create_user(email='socio@example.com', password='pw')

        self.assertEqual(str(user), 'socio@example.com')
        self.assertEqual(User.USERNAME_FIELD, 'email')
        self.assertEqual(User.REQUIRED_FIELDS, [])

    def test_role_helpers(self):
        admin = User.objects.create_user('a@example.com', 'pw', role=Role.ADMIN)
        receptionist = User.objects.create_user('r@example.com', 'pw', role=Role.RECEPTIONIST)
        member = User.objects.create_user('m@example.com', 'pw')

        self.assertEqual(
            [admin.is_gym_admin, admin.is_receptionist, admin.is_member], [True, False, False]
        )
        self.assertEqual(
            [receptionist.is_gym_admin, receptionist.is_receptionist, receptionist.is_member],
            [False, True, False],
        )
        self.assertEqual(
            [member.is_gym_admin, member.is_receptionist, member.is_member], [False, False, True]
        )


class PermissionTests(TestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.admin = User.objects.create_user('a@example.com', 'pw', role=Role.ADMIN)
        self.member = User.objects.create_user('m@example.com', 'pw')

    def _read(self, user):
        request = self.factory.get('/api/planes/')
        request.user = user
        return request

    def _write(self, user):
        request = self.factory.post('/api/planes/')
        request.user = user
        return request

    def test_admin_only_permission(self):
        permission = IsGymAdmin()

        self.assertTrue(permission.has_permission(self._read(self.admin), None))
        self.assertFalse(permission.has_permission(self._read(self.member), None))

    def test_admin_only_permission_rejects_anonymous(self):
        request = self._read(AnonymousUser())

        self.assertFalse(IsGymAdmin().has_permission(request, None))

    def test_read_only_permission_allows_reads_for_any_authenticated_user(self):
        permission = IsGymAdminOrReadOnly()

        self.assertTrue(permission.has_permission(self._read(self.member), None))
        self.assertFalse(permission.has_permission(self._write(self.member), None))
        self.assertTrue(permission.has_permission(self._write(self.admin), None))

    def test_read_only_permission_rejects_anonymous(self):
        request = self._read(AnonymousUser())

        self.assertFalse(IsGymAdminOrReadOnly().has_permission(request, None))


class CurrentUserViewTests(APITestCase):
    def test_returns_the_authenticated_user_with_its_role(self):
        user = User.objects.create_user(
            'admin@example.com', 'pw', role=Role.ADMIN, first_name='Ana', last_name='Gómez'
        )
        self.client.force_authenticate(user=user)

        response = self.client.get(reverse('current-user'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                'id': user.id,
                'email': 'admin@example.com',
                'first_name': 'Ana',
                'last_name': 'Gómez',
                'role': 'admin',
            },
        )

    def test_requires_authentication(self):
        response = self.client.get(reverse('current-user'))

        self.assertEqual(response.status_code, 401)
