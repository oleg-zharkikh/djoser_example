import base64

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from djoser.serializers import TokenCreateSerializer
from rest_framework import serializers

from users.models import Subscription

User = get_user_model()


class Base64ImageField(serializers.ImageField):
    """Поле обработка сохранения картинки в формате Base64."""
    def to_internal_value(self, data):
        if isinstance(data, str) and data.startswith('data:image'):
            format, image_encoded_base64_str = data.split(';base64,')
            file_extention = format.split('/')[-1]

            user_instance = None
            if self.parent and hasattr(self.parent, 'instance'):
                user_instance = self.parent.instance

            file_name = f'users/avatar_{user_instance.id}.{file_extention}'
            data = ContentFile(
                base64.b64decode(image_encoded_base64_str),
                name=file_name
            )

        return super().to_internal_value(data)


class UserDetailSerializer(serializers.ModelSerializer):
    """Профиль пользователя."""

    is_subscribed = serializers.SerializerMethodField()
    avatar = Base64ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = (
            'email',
            'id',
            'username',
            'first_name',
            'last_name',
            'is_subscribed',
            'avatar',
        )

    def get_is_subscribed(self, obj):
        """Определяет, подписан ли текущий пользователь на автора."""
        request = self.context.get('request')

        if not request or not request.user.is_authenticated:
            return False

        return Subscription.objects.filter(
            user=request.user,
            author=obj
        ).exists()


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Регистрация пользователя."""

    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = (
            'email',
            'id',
            'username',
            'first_name',
            'last_name',
            'password'
        )

    def create(self, validated_data):
        """Создание пользователя."""
        password = validated_data.pop('password')
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        """Обновление пользовательских данных."""
        password = validated_data.pop('password', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()
        return instance


class AvatarSerializer(serializers.ModelSerializer):
    """Установка и обновление аватара."""

    avatar = Base64ImageField(required=True)

    class Meta:
        model = User
        fields = ('avatar',)

    def update(self, instance, validated_data):
        """Обновление аватара."""
        instance.avatar = validated_data.get('avatar', instance.avatar)
        instance.save()
        return instance


class EmailTokenCreateSerializer(TokenCreateSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                raise serializers.ValidationError(
                    'Невозможно войти с предоставленными учетными данными.'
                )

            # Проверяем пароль
            if not user.check_password(password):
                raise serializers.ValidationError(
                    'Невозможно войти с предоставленными учетными данными.'
                )

            # Проверяем, активен ли пользователь
            if not user.is_active:
                raise serializers.ValidationError(
                    'Учетная запись неактивна.'
                )

            # устанавливаем пользователя как атрибут сериализатора
            self.user = user

        return attrs
