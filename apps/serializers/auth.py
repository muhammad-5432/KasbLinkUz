from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import ValidationError
from rest_framework.fields import CharField
from rest_framework.serializers import ModelSerializer, Serializer

from apps.models import User


class RegisterModelSerializer(ModelSerializer):
    password = CharField(write_only=True, validators=[validate_password])
    confirm_password = CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'confirm_password')

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('confirm_password'):
            raise ValidationError({'confirm_password': "Parollar mos kelmadi."})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(Serializer):
    login = CharField()
    password = CharField(write_only=True)


class PhoneSerializer(Serializer):
    phone = CharField(max_length=15)

    def validate_phone(self, value):
        if User.objects.filter(phone=value).exists():
            raise ValidationError("Bu raqam allaqachon ro'yxatdan o'tgan.")
        return value