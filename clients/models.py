from django.db import models
from users.models import User


class Client(models.Model):
    email = models.EmailField(
        unique=True,
        verbose_name='Email',
        help_text='Введите email клиента'
    )
    full_name = models.CharField(
        max_length=255,
        verbose_name='ФИО',
        help_text='Введите полное имя клиента'
    )
    comment = models.TextField(
        verbose_name='Комментарий',
        blank=True,
        null=True,
        help_text='Дополнительная информация о клиенте'
    )
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Владелец',
        related_name='clients'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        permissions = [
            ("can_view_any_client", "Может просматривать любых клиентов"),
        ]

    def __str__(self):
        return f'{self.full_name} ({self.email})'