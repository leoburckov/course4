from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """Кастомный менеджер для модели User без username."""

    def create_user(self, email, password=None, **extra_fields):
        """Создает и возвращает пользователя с email и паролем."""
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Создает и возвращает суперпользователя."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    email = models.EmailField(
        unique=True,
        verbose_name='Email',
        help_text='Введите email'
    )
    avatar = models.ImageField(
        upload_to='users/avatars/',
        verbose_name='Аватар',
        null=True,
        blank=True,
        help_text='Загрузите ваш аватар'
    )
    phone = models.CharField(
        max_length=20,
        verbose_name='Телефон',
        null=True,
        blank=True,
        help_text='Введите номер телефона'
    )
    country = models.CharField(
        max_length=100,
        verbose_name='Страна',
        null=True,
        blank=True,
        help_text='Введите страну'
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []  # Убрали 'username' из обязательных полей

    objects = UserManager()  # Добавляем кастомный менеджер

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        permissions = [
            ("can_view_any_mailing", "Может просматривать любые рассылки"),
            ("can_disable_mailing", "Может отключать рассылки"),
        ]

    def __str__(self):
        return f'{self.email} ({self.first_name} {self.last_name})' if self.first_name else self.email
