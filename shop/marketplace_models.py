from django.conf import settings
from django.db import models
from django.utils import timezone

class EmailOTP(models.Model):
    email = models.EmailField(db_index=True)
    code_hash = models.CharField(max_length=128)
    created = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    attempts = models.PositiveSmallIntegerField(default=0)

class Wallet(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="arn_wallet")
    balance = models.BigIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

class WalletTransaction(models.Model):
    KIND = [("sale","واریز فروش"),("commission","کارمزد ARN"),("refund","برگشت وجه"),("adjustment","اصلاح مدیریتی"),("withdrawal","برداشت")]
    wallet = models.ForeignKey(Wallet, on_delete=models.PROTECT, related_name="transactions")
    kind = models.CharField(max_length=20, choices=KIND)
    amount = models.PositiveBigIntegerField()
    direction = models.CharField(max_length=6, choices=[("credit","افزایش"),("debit","کاهش")])
    gross_amount = models.PositiveBigIntegerField(default=0)
    commission_amount = models.PositiveBigIntegerField(default=0)
    order = models.ForeignKey("shop.Order", on_delete=models.SET_NULL, null=True, blank=True, related_name="wallet_transactions")
    description = models.CharField(max_length=240, blank=True)
    created = models.DateTimeField(auto_now_add=True)

class ChatMessage(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="arn_chat_messages")
    sender_is_admin = models.BooleanField(default=False)
    body = models.TextField(max_length=4000)
    created = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)
    class Meta:
        ordering = ["created"]

class OrderStatusEvent(models.Model):
    order = models.ForeignKey("shop.Order", on_delete=models.CASCADE, related_name="status_events")
    status = models.CharField(max_length=20, choices=[("making","در حال ساخت"),("packing","در حال بسته‌بندی"),("shipping","در حال ارسال"),("arrived","به مقصد رسید"),("delivered","تحویل‌شده")])
    note = models.CharField(max_length=300, blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["created"]
