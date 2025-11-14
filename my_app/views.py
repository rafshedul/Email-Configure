from django.shortcuts import render

# Create your views here.
# app/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from .serializers import GenerateCodeSerializer, VerifyCodeSerializer
from .models import EmailVerification, Customer
from .utils import generate_unique_6digit

class GenerateEmailCodeAPIView(APIView):
    """
    POST: {"email": "user@example.com"}
    Generates unique 6-digit code, saves it, emails to the user.
    """
    def post(self, request):
        serializer = GenerateCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        email = serializer.validated_data['email']

        code = generate_unique_6digit(email)
        ev = EmailVerification.objects.create(
            email=email,
            code=code,
            is_used=False,
            expires_at=timezone.now() + timezone.timedelta(minutes=15) 
        )

        # Email পাঠানো
        subject = "verifyed code "
        message = f"verifyed code : {code}\n"
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [email]

        try:
            send_mail(subject, message, from_email, recipient_list, fail_silently=False)
        except Exception as e:
            
            ev.delete()
            return Response({"detail": "Verification failed"  + str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({"detail": "Chack Email"}, status=status.HTTP_200_OK)


class VerifyEmailCodeAPIView(APIView):
    """
    POST: {"email": "user@example.com", "code": "123456"}
    চেক করে — যদি মিলে এবং active হয় -> is_used=True এবং Customer.registration_status = 1 করে দেয়
    """
    def post(self, request):
        serializer = VerifyCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        email = serializer.validated_data['email']
        code = serializer.validated_data['code'].strip()

        try:
            ev = EmailVerification.objects.filter(email=email, code=code, is_used=False).latest('created_at')
        except EmailVerification.DoesNotExist:
            return Response({"detail": "The code doesn’t exist in the database."}, status=status.HTTP_400_BAD_REQUEST)

        if ev.is_expired():
            return Response({"detail": "Time Up"}, status=status.HTTP_400_BAD_REQUEST)

        # কোডটি ভ্যালিড — mark used and update customer
        ev.is_used = True
        ev.save()

        customer, created = Customer.objects.get_or_create(email=email)
        if customer.registration_status != 1:
            customer.registration_status = 1
            customer.save()

        return Response({"detail": "Successfully verified. Registration status updated."}, status=status.HTTP_200_OK)
