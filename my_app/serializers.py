# app/serializers.py
from rest_framework import serializers
from .models import EmailVerification, Customer

class GenerateCodeSerializer(serializers.Serializer):
    email = serializers.EmailField()

class VerifyCodeSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)
