from django.core.exceptions import ValidationError
from users.models import User
from django.db import models
from django.utils import timezone

class Recipient(models.Model):
    email = models.EmailField(verbose_name="Email")
    full_name = models.CharField(max_length=255, verbose_name="Имя")
    comment = models.TextField(blank=True, verbose_name="Комментарий")

    owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        verbose_name="Владелец",
        related_name="recipients",
        null=True,
        blank=True
    )
    def __str__(self):
        return f"{self.full_name} ({self.email})"

    class Meta:
        verbose_name = "Получатель"
        verbose_name_plural = "Получатели"

        constraints = [
            models.UniqueConstraint(
                fields=['owner', 'email'],
                name='unique_owner_email'
            )
        ]

class Message(models.Model):
    subject = models.CharField(max_length=255, verbose_name="Тема письма")
    body = models.TextField(verbose_name="Тело письма")

    owner = models.ForeignKey(
            User,
            on_delete=models.SET_NULL,
            verbose_name="Владелец",
            related_name="messages",
            null=True,
            blank=True
        )

    def __str__(self):
        return self.subject

    class Meta:
        verbose_name="Сообщение"
        verbose_name_plural = "Сообщения"


class Broadcast(models.Model):
    STATUS_CHOICES = [
        ('created', 'Создана'),
        ('started', 'Запущена'),
        ('finished', 'Завершена'),
        ('disabled', 'Отключена'),
    ]
    start_time = models.DateTimeField(verbose_name="Дата и время начала отправки", help_text="Формат %d.%m.%Y %H:%M")
    end_time = models.DateTimeField(verbose_name="Дата и время окончания отправки", help_text="Формат %d.%m.%Y %H:%M")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="created",verbose_name="Статус")
    message = models.ForeignKey(Message, on_delete=models.SET_NULL, related_name='broadcasts', null=True, blank=True, verbose_name="Сообщение")
    recipients = models.ManyToManyField(Recipient, related_name="broadcast", verbose_name="Получатели")

    owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        verbose_name="Владелец",
        related_name="broadcasts",
        null=True,
        blank=True
    )

    def clean(self):
        if self.pk is None and self.start_time and self.start_time < timezone.now():
            raise ValidationError({'start_time': "Дата начала не может быть в прошлом."})
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError({'end_time': "Дата окончания должна быть позже даты начала."})



    def update_status(self):
        if self.status == 'disabled':
            return
        current_time = timezone.now()
        if current_time < self.start_time:
            new_status = 'created'
        elif self.start_time <= current_time <= self.end_time:
            new_status = 'started'
        else:
            new_status = 'finished'
        if self.status != new_status:
            self.status = new_status
            self.save()


    def __str__(self):
        return f"Рассылка {self.id} ({self.status})"

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"


class Attempt(models.Model):
    STATUS_CHOICES = [
        ('success', 'Успешно'),
        ('failed', 'Не успешно'),
    ]

    attempt_time = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время попытки")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, verbose_name="Статус")
    server_response = models.TextField(blank=True, null=True, verbose_name="Ответ почтового сервера")

    broadcast = models.ForeignKey(
        Broadcast,
        on_delete=models.CASCADE,
        related_name='attempts',
        verbose_name="Рассылка"
    )

    def __str__(self):
        return f"Попытка {self.id} ({self.get_status_display()})"

    class Meta:
        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылок"