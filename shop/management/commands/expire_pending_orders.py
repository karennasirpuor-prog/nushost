from datetime import timedelta
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from shop.models import Order,Payment,Product

class Command(BaseCommand):
    help='Release inventory reserved by abandoned or failed unpaid orders.'

    def handle(self,*args,**options):
        cutoff=timezone.now()-timedelta(minutes=30)
        ids=Order.objects.filter(stock_reserved=True,payment_status='pending',created__lt=cutoff).values_list('id',flat=True)
        count=0
        for oid in ids.iterator():
            with transaction.atomic():
                order=Order.objects.select_for_update().filter(pk=oid,stock_reserved=True).first()
                if not order:continue
                for line in order.lines.all():
                    if line.product_id:
                        product=Product.objects.select_for_update().filter(pk=line.product_id).first()
                        if product:
                            product.stock+=line.quantity
                            product.save(update_fields=['stock'])
                order.stock_reserved=False
                order.payment_status='failed'
                order.save(update_fields=['stock_reserved','payment_status'])
                Payment.objects.filter(order=order,status='created').update(status='failed')
                count+=1
        self.stdout.write(self.style.SUCCESS(f'Released stock for {count} expired orders.'))
