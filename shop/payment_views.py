import requests
from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404,render,redirect
from django.urls import reverse
from django.utils import timezone
from django.http import HttpResponse
from .models import Payment,Order,Product,StoreSetting,Coupon

def _merchant():
    value=getattr(settings,'ZIBAL_MERCHANT','').strip()
    if value:return value
    row=StoreSetting.objects.filter(key='ZIBAL_MERCHANT',secret=True).first()
    if not row:return ''
    try:
        import base64,hashlib
        from cryptography.fernet import Fernet
        key=base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode()).digest())
        return Fernet(key).decrypt(row.value.encode()).decode().strip()
    except Exception:return ''

def _release_reserved(order):
    with transaction.atomic():
        locked=Order.objects.select_for_update().get(pk=order.pk)
        if not locked.stock_reserved:return
        for line in locked.lines.select_related('product').all():
            if line.product_id:
                product=Product.objects.select_for_update().filter(pk=line.product_id).first()
                if product:
                    product.stock+=line.quantity;product.save(update_fields=['stock'])
        locked.stock_reserved=False;locked.save(update_fields=['stock_reserved'])

REQUEST_URL='https://gateway.zibal.ir/v1/request'
VERIFY_URL='https://gateway.zibal.ir/v1/verify'
def start_payment(request,order):
 merchant=_merchant()
 if not merchant:
  order.payment_status='failed';order.save(update_fields=['payment_status']);_release_reserved(order)
  return render(request,'page.html',{'mode':'payment_error','message':'درگاه زیبال در تنظیمات برنامه مدیریت وارد نشده است.'},status=503)
 payment=Payment.objects.create(order=order,amount_rial=order.total*10,gateway='zibal')
 payload={'merchant':merchant,'amount':payment.amount_rial,'callbackUrl':request.build_absolute_uri(reverse('zibal_callback')),'orderId':str(order.pk),'description':f'ARN order #{order.pk}','mobile':order.mobile}
 try:
  res=requests.post(REQUEST_URL,json=payload,timeout=(5,20));res.raise_for_status();data=res.json()
 except (requests.RequestException,ValueError):
  payment.status='failed';payment.save(update_fields=['status'])
  order.payment_status='failed';order.save(update_fields=['payment_status']);_release_reserved(order)
  return render(request,'page.html',{'mode':'payment_error','message':'ارتباط با درگاه برقرار نشد.'},status=502)
 if data.get('result')!=100 or not data.get('trackId'):
  payment.status='failed';payment.raw_response={'result':data.get('result'),'message':data.get('message','')};payment.save(update_fields=['status','raw_response'])
  order.payment_status='failed';order.save(update_fields=['payment_status']);_release_reserved(order)
  return render(request,'page.html',{'mode':'payment_error','message':'درگاه درخواست پرداخت را نپذیرفت. پذیرنده را بررسی کنید.'},status=502)
 payment.authority=str(data['trackId']);payment.raw_response={'result':100};payment.save(update_fields=['authority','raw_response'])
 order.payment_status='pending';order.save(update_fields=['payment_status'])
 return redirect(f"https://gateway.zibal.ir/start/{payment.authority}")

def zibal_callback(request):
 track=str(request.GET.get('trackId','')).strip()
 payment=get_object_or_404(Payment.objects.select_related('order'),authority=track,gateway='zibal')
 order=payment.order
 if payment.status=='paid' and order.payment_status=='paid':
  return render(request,'page.html',{'mode':'thanks','order':order})
 if request.GET.get('success')!='1':
  payment.status='failed';payment.raw_response={'callback':'not_success'};payment.save(update_fields=['status','raw_response'])
  order.payment_status='failed';order.save(update_fields=['payment_status']);_release_reserved(order)
  return render(request,'page.html',{'mode':'payment_error','message':'پرداخت تکمیل نشد.'})
 merchant=_merchant()
 if not merchant:return HttpResponse('درگاه تنظیم نشده است.',status=503)
 try:
  res=requests.post(VERIFY_URL,json={'merchant':merchant,'trackId':int(track)},timeout=(5,20));res.raise_for_status();data=res.json()
 except (requests.RequestException,ValueError):return HttpResponse('تأیید پرداخت موقتاً ممکن نیست؛ دوباره تلاش کنید.',status=502)
 if data.get('result')!=100 or int(data.get('amount') or 0)!=payment.amount_rial:
  payment.status='failed';payment.raw_response={'result':data.get('result'),'amount':data.get('amount')};payment.save(update_fields=['status','raw_response'])
  order.payment_status='failed';order.save(update_fields=['payment_status']);_release_reserved(order)
  return render(request,'page.html',{'mode':'payment_error','message':'تأیید پرداخت یا تطبیق مبلغ ناموفق بود.'},status=400)
 with transaction.atomic():
  payment=Payment.objects.select_for_update().get(pk=payment.pk)
  order=Order.objects.select_for_update().get(pk=order.pk)
  if payment.status!='paid':
   payment.status='paid';payment.reference_id=str(data.get('refNumber') or data.get('referenceNumber') or '')
   payment.raw_response={'result':100,'amount':data.get('amount')};payment.verified_at=timezone.now()
   payment.save(update_fields=['status','reference_id','raw_response','verified_at'])
   order.payment_status='paid';order.stock_reserved=False
   order.save(update_fields=['payment_status','stock_reserved'])
   from .marketplace_views import record_successful_sale
   record_successful_sale(order)
   if order.coupon_id:
    coupon=Coupon.objects.select_for_update().get(pk=order.coupon_id)
    coupon.used_count+=1;coupon.save(update_fields=['used_count'])
 order.refresh_from_db()
 return render(request,'page.html',{'mode':'thanks','order':order})
