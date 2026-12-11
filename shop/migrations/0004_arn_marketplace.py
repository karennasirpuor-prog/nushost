from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0003_merge_0002_smsmessage_and_stock_reserved"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.AlterField(
            model_name="order", name="status",
            field=models.CharField(choices=[("making","در حال ساخت"),("packing","در حال بسته‌بندی"),("shipping","در حال ارسال"),("arrived","به مقصد رسید"),("delivered","تحویل‌شده")], default="making", max_length=20),
        ),
        migrations.CreateModel(name="EmailOTP", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("email",models.EmailField(db_index=True,max_length=254)),
            ("code_hash",models.CharField(max_length=128)),
            ("created",models.DateTimeField(auto_now_add=True)),
            ("expires_at",models.DateTimeField()),
            ("used",models.BooleanField(default=False)),
            ("attempts",models.PositiveSmallIntegerField(default=0)),
        ]),
        migrations.CreateModel(name="Wallet", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("balance",models.BigIntegerField(default=0)),
            ("updated",models.DateTimeField(auto_now=True)),
            ("user",models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,related_name="arn_wallet",to=settings.AUTH_USER_MODEL)),
        ]),
        migrations.CreateModel(name="WalletTransaction", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("kind",models.CharField(choices=[("sale","واریز فروش"),("commission","کارمزد ARN"),("refund","برگشت وجه"),("adjustment","اصلاح مدیریتی"),("withdrawal","برداشت")],max_length=20)),
            ("amount",models.PositiveBigIntegerField()),
            ("direction",models.CharField(choices=[("credit","افزایش"),("debit","کاهش")],max_length=6)),
            ("gross_amount",models.PositiveBigIntegerField(default=0)),
            ("commission_amount",models.PositiveBigIntegerField(default=0)),
            ("description",models.CharField(blank=True,max_length=240)),
            ("created",models.DateTimeField(auto_now_add=True)),
            ("order",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,related_name="wallet_transactions",to="shop.order")),
            ("wallet",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="transactions",to="shop.wallet")),
        ]),
        migrations.CreateModel(name="ChatMessage", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("sender_is_admin",models.BooleanField(default=False)),
            ("body",models.TextField(max_length=4000)),
            ("created",models.DateTimeField(auto_now_add=True)),
            ("read",models.BooleanField(default=False)),
            ("user",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="arn_chat_messages",to=settings.AUTH_USER_MODEL)),
        ], options={"ordering":["created"]}),
        migrations.CreateModel(name="OrderStatusEvent", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("status",models.CharField(choices=[("making","در حال ساخت"),("packing","در حال بسته‌بندی"),("shipping","در حال ارسال"),("arrived","به مقصد رسید"),("delivered","تحویل‌شده")],max_length=20)),
            ("note",models.CharField(blank=True,max_length=300)),
            ("created",models.DateTimeField(auto_now_add=True)),
            ("changed_by",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL)),
            ("order",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="status_events",to="shop.order")),
        ], options={"ordering":["created"]}),
    ]
