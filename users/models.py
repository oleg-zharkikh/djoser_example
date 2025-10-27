from django.contrib.auth.models import AbstractUser
from django.db import models

from .constants import (EMAIL_MAX_LENGTH, FIRST_NAME_MAX_LENGTH,
                        LAST_NAME_MAX_LENGTH, USERNAME_MAX_LENGTH)
from .validators import username_validator


class User(AbstractUser):
    """Пользователь."""

    email = models.EmailField(
        max_length=EMAIL_MAX_LENGTH,
        verbose_name='электронная почта',
        unique=True,
        error_messages={
            'unique': 'Пользователь с таким email уже существует',
            'blank': 'Email не может быть пустым'
        }
    )

    username = models.CharField(
        validators=(username_validator, ),
        max_length=USERNAME_MAX_LENGTH,
        verbose_name='имя пользователя',
        unique=True,
        error_messages={
            'unique': 'Пользователь с таким именем уже существует',
            'blank': 'Имя пользователя не может быть пустым'
        }
    )

    first_name = models.CharField(
        max_length=FIRST_NAME_MAX_LENGTH,
        verbose_name='имя'
    )

    last_name = models.CharField(
        max_length=LAST_NAME_MAX_LENGTH,
        verbose_name='фамилия'
    )

    avatar = models.ImageField(
        upload_to='avatars/',
        null=True,
        default=None,
        verbose_name='аватар'
    )

    class Meta:
        verbose_name = 'пользователь'
        verbose_name_plural = 'пользователи'

    def __str__(self):
        return self.username


class Subscription(models.Model):
    """Подписка на пользователя."""

    user = models.ForeignKey(
        verbose_name='подписчик',
        related_name='s0ubscriptions',
        to=User,
        on_delete=models.CASCADE
    )

    author = models.ForeignKey(
        verbose_name='автор',
        related_name='subscribers',
        to=User,
        on_delete=models.CASCADE
    )

    class Meta:
        verbose_name = 'подписка'
        verbose_name_plural = 'подписки'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'author'],
                name='unique_suscription'
            )
        ]

    def __str__(self):
        return f'{self.user} подписан на {self.author}'
