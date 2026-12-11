import json,hmac,os,base64,hashlib
from datetime import timedelta
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Sum,Count
from .models import Product,Category,Order,OrderLine,AdRequest,AdPlacement,Vendor,StoreSetting,Coupon,Payment

def _auth(request):
    expected=getattr(settings,'ARN_MANAGER_TOKEN','')
    supplied=request.headers.get('X-ARN-TOKEN','')
    return bool(expected and supplied and hmac.compare_digest(expected,supplied))

def _json(request):
    try:return json.loads(request.body or b'{}')
    except Exception:return {}

def _secret(value):
    from cryptography.fernet import Fernet
    key=base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode()).digest())
    return Fernet(key).encrypt(value.encode()).decode()

def _unsecret(value):
    from cryptography.fernet import Fernet
    key=base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode()).digest())
    return Fernet(key).decrypt(value.encode()).decode()

@csrf_exempt
def manager_api(request,resource):
    if not _auth(request):return JsonResponse({'error':'توکن مدیریت نامعتبر است.'},status=401)
    if resource=='dashboard' and request.method=='GET':
        return JsonResponse({'products':Product.objects.count(),'orders':Order.objects.count(),'pending_orders':Order.objects.filter(payment_status='pending').count(),'pending_ads':AdRequest.objects.filter(status='pending').count(),'vendors_pending':Vendor.objects.filter(approved=False).count(),'revenue':Payment.objects.filter(status='paid').aggregate(v=Sum('amount_rial'))['v'] or 0})
    if resource=='products':
        if request.method=='GET':
            return JsonResponse({'items':list(Product.objects.select_related('category','vendor').values('id','title','price','stock','active','category__title','vendor__store_name'))})
        d=_json(request)
        if request.method=='POST':
            try:
                cat=Category.objects.get(pk=int(d['category_id']))
                p=Product.objects.create(category=cat,title=d['title'].strip(),description=d.get('description',''),price=int(d['price']),stock=int(d.get('stock',0)),image_url=d.get('image_url',''),active=bool(d.get('active',True)))
                return JsonResponse({'id':p.id,'message':'محصول ایجاد شد.'},status=201)
            except Exception as e:return JsonResponse({'error':str(e)},status=400)
    if resource=='categories' and request.method=='GET':
        return JsonResponse({'items':list(Category.objects.values('id','title','active'))})
    if resource=='orders':
        if request.method=='GET':
            return JsonResponse({'items':list(Order.objects.values('id','name','mobile','total','status','payment_status','created'))})
        if request.method=='POST':
            d=_json(request)
            try:
                o=Order.objects.get(pk=int(d['id']));old_status=o.status;o.status=d['status']
                if o.status not in dict(Order.STATUS):return JsonResponse({'error':'وضعیت نامعتبر است.'},status=400)
                o.save(update_fields=['status'])
                if old_status!=o.status:
                    from .marketplace_models import OrderStatusEvent
                    OrderStatusEvent.objects.create(order=o,status=o.status,note='به‌روزرسانی از پنل مدیریت API')
                return JsonResponse({'message':'وضعیت سفارش به‌روزرسانی شد.'})
            except Exception:return JsonResponse({'error':'سفارش پیدا نشد.'},status=404)
    if resource=='ads':
        if request.method=='GET':
            return JsonResponse({'items':list(AdRequest.objects.select_related('placement').values('id','advertiser','mobile','placement__name','days','price','status','paid','impressions','clicks'))})
        if request.method=='POST':
            d=_json(request)
            try:
                ad=AdRequest.objects.get(pk=int(d['id']))
                status=d['status']
                if status not in ('approved','rejected'):return JsonResponse({'error':'وضعیت نامعتبر است.'},status=400)
                ad.status=status;ad.price=ad.price or (ad.placement.weekly_price*ad.days+6)//7;ad.save()
                return JsonResponse({'message':'درخواست تبلیغ به‌روزرسانی شد.'})
            except Exception:return JsonResponse({'error':'درخواست تبلیغ پیدا نشد.'},status=404)
    if resource=='vendors':
        if request.method=='GET':return JsonResponse({'items':list(Vendor.objects.values('id','store_name','phone','approved','commission_percent'))})
        if request.method=='POST':
            d=_json(request)
            try:
                v=Vendor.objects.get(pk=int(d['id']));v.approved=bool(d['approved']);v.save(update_fields=['approved'])
                return JsonResponse({'message':'وضعیت فروشنده به‌روزرسانی شد.'})
            except Exception:return JsonResponse({'error':'فروشنده پیدا نشد.'},status=404)
    if resource=='settings':
        if request.method=='GET':
            return JsonResponse({'items':[{'key':s.key,'configured':bool(s.value),'secret':s.secret} for s in StoreSetting.objects.all()]})
        if request.method=='POST':
            d=_json(request);key=str(d.get('key','')).strip();value=str(d.get('value',''))
            allowed={'ZIBAL_MERCHANT','SMS_API_KEY','SMS_API_URL','SMS_SENDER'}
            if key not in allowed or not value:return JsonResponse({'error':'کلید یا مقدار مجاز نیست.'},status=400)
            StoreSetting.objects.update_or_create(key=key,defaults={'value':_secret(value),'secret':True})
            return JsonResponse({'message':'کلید به‌صورت رمزنگاری‌شده ذخیره شد.'})
    return JsonResponse({'error':'درخواست پشتیبانی نمی‌شود.'},status=405)
