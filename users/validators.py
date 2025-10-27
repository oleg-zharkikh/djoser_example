import re

from rest_framework.exceptions import ValidationError


def username_validator(value):

    if not re.fullmatch(r'^[\w.@+-]+\Z', value):
        raise ValidationError(('Имя пользователя должно состоять из букв, цифр'
                               ' и символов @/./+/-/_.'))
    return value
