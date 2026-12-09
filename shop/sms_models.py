from django.db import models
from django.utils import timezone

class SmsMessage(models.Model):
    STATUS = [
        ("queued", "در صف"),
        ("claimed", "دریافت‌شده توسط گوشی"),
        ("sent", "ارسال‌شده به شبکه"),
        ("failed", "ناموفق"),
    ]
    recipient = models.CharField(max_length=20)
    body = models.CharField(max_length=1000)
    status = models.CharField(max_length=12, choices=STATUS, default="queued", db_index=True)
    provider_message_id = models.CharField(max_length=100, blank=True)
    error = models.CharField(max_length=500, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    claimed_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["status", "created_at"])]

    def __str__(self):
        return f"{self.recipient} ({self.status})"
