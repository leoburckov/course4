from django.db import models
from users.models import User
from clients.models import Client


class Message(models.Model):
    subject = models.CharField(
        max_length=255,
        verbose_name='Тема письма',
        help_text='Введите тему письма'
    )
    body = models.TextField(
        verbose_name='Тело письма',
        help_text='Введите содержание письма'
    )
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Владелец',
        related_name='messages'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        permissions = [
            ("can_view_any_message", "Может просматривать любые сообщения"),
        ]

    def __str__(self):
        return self.subject


class Mailing(models.Model):
    STATUS_CHOICES = [
        ('created', 'Создана'),
        ('started', 'Запущена'),
        ('completed', 'Завершена'),
    ]

    start_time = models.DateTimeField(
        verbose_name='Время начала рассылки',
        help_text='Укажите время начала рассылки'
    )
    end_time = models.DateTimeField(
        verbose_name='Время окончания рассылки',
        help_text='Укажите время окончания рассылки'
    )
    frequency = models.CharField(
        max_length=20,
        choices=[
            ('once', 'Один раз'),
            ('daily', 'Ежедневно'),
            ('weekly', 'Еженедельно'),
            ('monthly', 'Ежемесячно'),
        ],
        default='once',
        verbose_name='Периодичность'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='created',
        verbose_name='Статус рассылки'
    )
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        verbose_name='Сообщение',
        related_name='mailings'
    )
    clients = models.ManyToManyField(
        Client,
        verbose_name='Клиенты',
        related_name='mailings'
    )
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Владелец',
        related_name='mailings'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активна'
    )

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'
        permissions = [
            ("can_view_any_mailing", "Может просматривать любые рассылки"),
            ("can_disable_mailing", "Может отключать рассылки"),
        ]

    def __str__(self):
        return f'Рассылка #{self.id} - {self.message.subject}'


class MailingAttempt(models.Model):
    STATUS_CHOICES = [
        ('success', 'Успешно'),
        ('failed', 'Не успешно'),
    ]

    mailing = models.ForeignKey(
        Mailing,
        on_delete=models.CASCADE,
        verbose_name='Рассылка',
        related_name='attempts'
    )
    attempt_time = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Время попытки'
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        verbose_name='Статус попытки'
    )
    server_response = models.TextField(
        verbose_name='Ответ сервера',
        blank=True,
        null=True
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        verbose_name='Клиент',
        related_name='attempts'
    )

    class Meta:
        verbose_name = 'Попытка рассылки'
        verbose_name_plural = 'Попытки рассылки'
        ordering = ['-attempt_time']

    def __str__(self):
        return f'Попытка #{self.id} - {self.status}'