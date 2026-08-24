from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    ADMIN = 'admin', _('Administrador')
    RECEPTIONIST = 'receptionist', _('Recepcionista')
    MEMBER = 'member', _('Socio')


class UserManager(BaseUserManager):
    """Manager for the email-based user model."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('El email es obligatorio')

        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        extra_fields.setdefault('role', Role.MEMBER)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', Role.ADMIN)

        if extra_fields['is_staff'] is not True:
            raise ValueError('Un superusuario debe tener is_staff=True')
        if extra_fields['is_superuser'] is not True:
            raise ValueError('Un superusuario debe tener is_superuser=True')

        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    email = models.EmailField(_('email'), unique=True)
    role = models.CharField(_('rol'), max_length=20, choices=Role.choices, default=Role.MEMBER)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = _('usuario')
        verbose_name_plural = _('usuarios')
        ordering = ('email',)

    def __str__(self):
        return self.email

    @property
    def is_gym_admin(self):
        return self.role == Role.ADMIN

    @property
    def is_receptionist(self):
        return self.role == Role.RECEPTIONIST

    @property
    def is_member(self):
        return self.role == Role.MEMBER
