import re
from django.conf import settings
from django.core.exceptions import ValidationError
from .sms_models import SmsMessage

IRAN_MOBILE = re.compile(r"^(?:\+98|0098|0)?9\d{9}$")

def normalize_iran_mobile(value: str) -> str:
    value = re.sub(r"[\s()-]", "", str(value or ""))
    if value.startswith("0098"):
        value = "+98" + value[4:]
    elif value.startswith("0"):
        value = "+98" + value[1:]
    elif value.startswith("9"):
        value = "+98" + value
    if not re.fullmatch(r"\+989\d{9}", value):
        raise ValidationError("شماره باید یک موبایل معتبر ایران باشد.")
    return value

def enqueue_sms(recipient: str, body: str) -> SmsMessage:
    if not getattr(settings, "ARN_SMS_GATEWAY_ENABLED", False):
        raise ValidationError("درگاه پیامک ARN فعال نشده است.")
    recipient = normalize_iran_mobile(recipient)
    body = str(body or "").strip()
    if not body or len(body) > 1000:
        raise ValidationError("متن پیامک باید بین ۱ تا ۱۰۰۰ نویسه باشد.")
    return SmsMessage.objects.create(recipient=recipient, body=body)
