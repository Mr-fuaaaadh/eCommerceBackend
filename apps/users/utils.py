from django.core.mail import send_mail
from django.conf import settings

def send_verification_email(user, uid, token):
    verify_url = f"http://localhost:8000/api/users/verify-email/{uid}/{token}/"
    subject = "Verify Your Email"
    message = f"Hi {user.username},\n\nClick to verify your email:\n{verify_url}"
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])

def send_reset_email(user, uid, token):
    reset_url = f"http://localhost:8000/api/users/reset-password/{uid}/{token}/"
    subject = "Password Reset Request"
    message = f"Hi {user.username},\n\nClick to reset your password:\n{reset_url}"
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])
