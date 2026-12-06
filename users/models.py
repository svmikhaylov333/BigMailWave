import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True, verbose_name="email")
    phone = models.CharField(max_length=11, verbose_name="phone", blank=True, null=True, help_text="Введите номер телефона")
    country = models.CharField(max_length=20, verbose_name="country", blank=True, null=True, help_text="Выберите страну")
    avatar = models.ImageField(upload_to="users/avatars/", verbose_name="avatar", blank=True, null=True, help_text="Загрузите аватар")

    token = models.CharField(max_length=100, verbose_name="token", blank=True, null=True)

    ROLE_CHOICES = (
        ('user', 'Пользователь'),
        ('manager', 'Менеджер'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user', verbose_name="Роль")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []



    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"


    def __str__(self):
        return self.email


