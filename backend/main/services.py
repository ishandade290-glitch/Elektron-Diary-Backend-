from django.core.mail import send_mail
from django.conf import settings
from .models import EmailVerificationCode
#Services.py


def send_verification_code(user):
    EmailVerificationCode.objects.filter(user=user, is_verified=False).delete()

    verification = EmailVerificationCode.objects.create(user=user)

    send_mail(
        subject="Подтверждение Email",
        message=f"Ваш код подтверждения: {verification.code}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )

    return verification

def verify_email_code(user, code):
    try:
        verification = EmailVerificationCode.objects.get(
            user=user,
            code=code,
            is_verified=False
        )
    except EmailVerificationCode.DoesNotExist:
        return False

    if verification.is_expired():
        verification.delete()
        return False

    verification.is_verified = True
    verification.save()

    user.is_active = True
    user.save(update_fields=["is_active"])

    return True










