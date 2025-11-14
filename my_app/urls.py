# app/urls.py
from django.urls import path
from .views import GenerateEmailCodeAPIView, VerifyEmailCodeAPIView

urlpatterns = [
    path('generate-code/', GenerateEmailCodeAPIView.as_view(), name='generate-code'),
    path('verify-code/', VerifyEmailCodeAPIView.as_view(), name='verify-code'),
]
