# app/utils.py
import random
from django.utils import timezone
from .models import EmailVerification
from datetime import timedelta

def generate_unique_6digit(email, attempts=10):
    """
    ইউনিক 6 ডিজিট জেনারেট করে দেয় — একই ইমেইলের জন্য active (not used & not expired) কোডের সঙ্গে clash হলে পুনরায় চেষ্টা করে।
    """
    for _ in range(attempts):
        code = f"{random.randint(0, 999999):06d}"
        exists = EmailVerification.objects.filter(
            email=email,
            code=code,
            is_used=False,
            expires_at__gt=timezone.now()
        ).exists()
        if not exists:
            return code
    # খুব দুর্লভ ক্ষেত্রে — শেষ বিকল্প হিসেবে random uuid truncated
    return f"{random.randint(0, 999999):06d}"
