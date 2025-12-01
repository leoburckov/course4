from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from .models import Mailing, MailingAttempt
import logging

logger = logging.getLogger(__name__)


@shared_task
def send_mailing(mailing_id):
    """Отправка рассылки по ID"""
    try:
        mailing = Mailing.objects.get(id=mailing_id)

        # Обновляем статус рассылки
        mailing.status = Mailing.STATUS_STARTED
        mailing.save()

        # Отправляем каждому клиенту
        for client in mailing.clients.all():
            try:
                # Отправляем email
                send_mail(
                    subject=mailing.message.subject,
                    message=mailing.message.body,
                    from_email=None,  # Используется DEFAULT_FROM_EMAIL из settings
                    recipient_list=[client.email],
                    fail_silently=False,
                )

                # Создаем успешную попытку
                MailingAttempt.objects.create(
                    mailing=mailing,
                    client=client,
                    status=MailingAttempt.STATUS_SUCCESS,
                    server_response='Успешно отправлено'
                )

                logger.info(f"Письмо успешно отправлено клиенту {client.email} для рассылки {mailing_id}")

            except Exception as e:
                # Создаем неудачную попытку
                MailingAttempt.objects.create(
                    mailing=mailing,
                    client=client,
                    status=MailingAttempt.STATUS_FAILED,
                    server_response=str(e)
                )

                logger.error(f"Ошибка при отправке письма клиенту {client.email}: {e}")

        # Проверяем, завершилась ли рассылка по времени
        if timezone.now() > mailing.end_time:
            mailing.status = Mailing.STATUS_COMPLETED
            mailing.save()
            logger.info(f"Рассылка {mailing_id} завершена по времени")

    except Mailing.DoesNotExist:
        logger.error(f"Рассылка с ID {mailing_id} не найдена")
    except Exception as e:
        logger.error(f"Ошибка при отправке рассылки {mailing_id}: {e}")


@shared_task
def check_and_send_mailings():
    """Периодическая задача для проверки и отправки рассылок"""
    now = timezone.now()

    # Находим рассылки, которые нужно запустить
    mailings = Mailing.objects.filter(
        status=Mailing.STATUS_CREATED,
        start_time__lte=now,
        end_time__gte=now
    )

    for mailing in mailings:
        send_mailing.delay(mailing.id)
        logger.info(f"Запущена автоматическая отправка рассылки {mailing.id}")

    # Завершаем старые рассылки
    completed_mailings = Mailing.objects.filter(
        status=Mailing.STATUS_STARTED,
        end_time__lt=now
    )

    for mailing in completed_mailings:
        mailing.status = Mailing.STATUS_COMPLETED
        mailing.save()
        logger.info(f"Рассылка {mailing.id} помечена как завершенная")

    return f"Проверено {len(mailings)} рассылок, завершено {len(completed_mailings)}"
