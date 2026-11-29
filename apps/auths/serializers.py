from typing import Any

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from rest_framework.serializers import (
    ModelSerializer, 
    Serializer, 
    EmailField, 
    CharField, 
    ValidationError, 
)

CustomUser = get_user_model()

class UserRegisterSerializer(Serializer) :
    """
    Serializer for user registation. 
    """

    email = EmailField(
        required=True, 
        max_length=CustomUser.EMAIL_MAX_LENGTH, 
    )
    first_name = CharField(
            required=True, 
            max_length=CustomUser.FULL_NAME_MAX_LENGTH, 
    )
    last_name = CharField(
            required=True, 
            max_length=CustomUser.FULL_NAME_MAX_LENGTH, 
    )
    password = CharField(
        required=True, 
        write_only=True, 
        validators=[validate_password], 
    )

    def validate_email(self, value:str) -> str:
        """Validates the email field."""
        email=value.lower().strip()

        if CustomUser.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                detial=["A user with this eamil already exists."]
            )
        return email 

    def create(self, validated_data: dict[str, Any]) -> CustomUser:
        "Creates a new user."
        return CustomUser.objects.create_user(**validated_data)

class UserLoginSerializer(Serializer): 
    """
    Serializer for user login. 
    """
    email = EmailField(
        required=True, 
        max_length=CustomUser.EMAIL_MAX_LENGTH, 
    )
    password = CharField(
        required=True, 
        write_only=True, 
        max_length=CustomUser.PASSWORD_MAX_LENGTH, 
    )

    def validate_email(self, value: str) -> str:
        """Validates the email fields"""
        return value.lower().strip()

    def validate(self, attrs:dict[str, Any]) -> dict[str, Any]:
        """Validates the login credentials."""
        email=attrs["email"]
        password=attrs["password"]

        user = CustomUser.objects.filter(
            email__iexact=email,
        ).first()

        if (
            not user
            or not user.check_password(password)
            or not user.is_active
        ):
            raise ValidationError(
                detial="Invalid email or password."
            )

        attrs["user"] = user
        
        return attrs


class UserProfileSerializer(ModelSerializer):
    """
    Serializer for the authenticated user's profile
    """ 
    class Meta: 
        """Serializer"""
        model = CustomUser
        fields= (
            "id", 
            "email", 
            "first_name", 
            "last_name", 
        )

        read_only_fields = (
            "id", 
            "email",
        )