

# Create your models here.
# app/models.py
from django.db import models
from django.utils import timezone
from datetime import timedelta
import uuid

class Customer(models.Model):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255, blank=True)
    registration_status = models.IntegerField(default=0)  # 0 = not verified, 1 = verified
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email

class EmailVerification(models.Model):
    email = models.EmailField(db_index=True)
    code = models.CharField(max_length=6)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        indexes = [
            models.Index(fields=['email','code']),
        ]

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=15)  
        super().save(*args, **kwargs)

    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"{self.email} - {self.code} ({'used' if self.is_used else 'unused'})"
