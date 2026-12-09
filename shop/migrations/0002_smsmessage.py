from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("shop", "0001_initial")]
    operations = [
        migrations.CreateModel(
            name="SmsMessage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("recipient", models.CharField(max_length=20)),
                ("body", models.CharField(max_length=1000)),
                ("status", models.CharField(choices=[("queued", "در صف"), ("claimed", "دریافت‌شده توسط گوشی"), ("sent", "ارسال‌شده به شبکه"), ("failed", "ناموفق")], db_index=True, default="queued", max_length=12)),
                ("provider_message_id", models.CharField(blank=True, max_length=100)),
                ("error", models.CharField(blank=True, max_length=500)),
                ("attempts", models.PositiveSmallIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("claimed_at", models.DateTimeField(blank=True, null=True)),
                ("finished_at", models.DateTimeField(blank=True, null=True)),
            ],
            options={"ordering": ["created_at"]},
        ),
        migrations.AddIndex(
            model_name="smsmessage",
            index=models.Index(fields=["status", "created_at"], name="shop_smsmes_status_6a5e8b_idx"),
        ),
    ]
