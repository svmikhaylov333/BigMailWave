from django.core.mail import send_mail
from django.utils import timezone

from .models import Broadcast, Attempt


def send_broadcast(broadcast: Broadcast) -> dict:
    now = timezone.now()

    if broadcast.status == 'finished':
        return {
            "error": "Рассылка уже завершена.",
            "sent": 0,
            "failed": 0,
        }

    if broadcast.status == 'disabled':
        return {
            "error": "Рассылка отключена менеджером и не может быть отправлена.",
            "sent": 0,
            "failed": 0,
        }


    if not (broadcast.start_time <= now <= broadcast.end_time):
        return {
            "error": "Рассылка не может быть запущена: текущее время вне интервала start_time–end_time.",
            "sent": 0,
            "failed": 0,
        }


    recipients = broadcast.recipients.all()
    if not recipients.exists():
        return {
            "error": "У рассылки нет получателей.",
            "sent": 0,
            "failed": 0,
        }

    if not broadcast.message:
        return {
            "error": "У рассылки не выбрано сообщение.",
            "sent": 0,
            "failed": 0,
        }


    attempts = []
    sent = 0
    failed = 0

    for recipient in recipients:
        try:
            send_mail(
                subject=broadcast.message.subject,
                message=broadcast.message.body,
                from_email=None,
                recipient_list=[recipient.email],
                fail_silently=False,
            )
            attempts.append(Attempt(
                broadcast=broadcast,
                status="success",
                server_response="ОК",
            ))
            sent += 1
        except Exception as e:
            attempts.append(Attempt(
                broadcast=broadcast,
                status="failed",
                server_response=str(e),
            ))
            failed += 1


    Attempt.objects.bulk_create(attempts)


    broadcast.update_status()

    return {"sent": sent, "failed": failed, "error": None}