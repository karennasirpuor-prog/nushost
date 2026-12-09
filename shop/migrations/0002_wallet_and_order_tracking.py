from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('shop', '0001_initial')]
    def forwards(apps, schema_editor):
        Order = apps.get_model('shop', 'Order')
        mapping = {'new': 'making', 'preparing': 'packing', 'sent': 'shipping'}
        for old, new in mapping.items():
            Order.objects.filter(status=old).update(status=new)

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='order',
            name='status',
            field=models.CharField(max_length=20, default='making', choices=[
                ('making', 'در حال ساخت'),
                ('packing', 'در حال بسته‌بندی'),
                ('shipping', 'در حال ارسال'),
                ('arrived', 'به مقصد رسیده'),
                ('delivered', 'تحویل‌شده'),
            ]),
        ),
        migrations.CreateModel(
            name='Wallet',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False, auto_created=True, verbose_name='ID')),
                ('balance', models.PositiveBigIntegerField(default=0)),
                ('updated', models.DateTimeField(auto_now=True)),
                ('user', models.OneToOneField(to='auth.user', related_name='arn_wallet', on_delete=django.db.models.deletion.CASCADE)),
            ],
        ),
        migrations.CreateModel(
            name='WalletTransaction',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False, auto_created=True, verbose_name='ID')),
                ('kind', models.CharField(max_length=20, choices=[('credit', 'واریز'), ('debit', 'برداشت'), ('commission', 'کارمزد ARN'), ('refund', 'بازگشت وجه')])),
                ('amount', models.PositiveBigIntegerField()),
                ('description', models.CharField(max_length=240, blank=True)),
                ('created', models.DateTimeField(auto_now_add=True)),
                ('order', models.ForeignKey(to='shop.order', null=True, blank=True, related_name='wallet_transactions', on_delete=django.db.models.deletion.SET_NULL)),
                ('wallet', models.ForeignKey(to='shop.wallet', related_name='transactions', on_delete=django.db.models.deletion.PROTECT)),
            ],
            options={'ordering': ['-created']},
        ),
    ]
