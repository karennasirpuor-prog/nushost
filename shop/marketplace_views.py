import hashlib, hmac, secrets
from datetime import timedelta
from urllib.parse import urlencode
import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from .models import Product, Category, Order, OrderLine, Vendor
from .marketplace_models import EmailOTP, Wallet, WalletTransaction, ChatMessage, OrderStatusEvent

def _hash_code(code):
    return hmac.new(settings.SECRET_KEY.encode(), code.encode(), hashlib.sha256).hexdigest()

@require_http_methods(["GET","POST"])
def request_email_code(request):
    if request.method == "POST":
        email = request.POST.get("email","").strip().lower()
        if not email:
            messages.error(request,"ایمیل را وارد کنید.")
            return render(request,"marketplace.html",{"mode":"email_login"})
        code = f"{secrets.randbelow(900000)+100000}"
        EmailOTP.objects.filter(email=email,used=False).update(used=True)
        EmailOTP.objects.create(email=email,code_hash=_hash_code(code),expires_at=timezone.now()+timedelta(minutes=10))
        try:
            send_mail("کد ورود ARN",f"کد یک‌بارمصرف شما: {code}\nاین کد تا ۱۰ دقیقه معتبر است.",settings.DEFAULT_FROM_EMAIL,[email],fail_silently=False)
        except Exception:
            if settings.DEBUG:
                request.session["arn_debug_otp"] = code
                messages.warning(request,"ارسال ایمیل در حالت توسعه فعال نیست؛ کد آزمایشی در همین صفحه نمایش داده شده است.")
                return render(request,"marketplace.html",{"mode":"email_verify","email":email,"debug_code":code})
            messages.error(request,"ارسال ایمیل انجام نشد. تنظیمات SMTP را بررسی کنید.")
            return render(request,"marketplace.html",{"mode":"email_login"})
        request.session["arn_otp_email"] = email
        return redirect("arn_verify_email")
    return render(request,"marketplace.html",{"mode":"email_login"})

@require_http_methods(["GET","POST"])
def verify_email_code(request):
    email=request.session.get("arn_otp_email") or request.POST.get("email","").strip().lower()
    if request.method=="POST":
        code=request.POST.get("code","").strip()
        otp=EmailOTP.objects.filter(email=email,used=False,expires_at__gt=timezone.now()).order_by("-created").first()
        if not otp or otp.attempts>=5 or not hmac.compare_digest(otp.code_hash,_hash_code(code)):
            if otp:
                otp.attempts+=1;otp.save(update_fields=["attempts"])
            messages.error(request,"کد نامعتبر یا منقضی شده است.")
            return render(request,"marketplace.html",{"mode":"email_verify","email":email})
        otp.used=True;otp.save(update_fields=["used"])
        user=User.objects.filter(email__iexact=email).first()
        if not user:
            base=email.split("@")[0][:120] or "arnuser"
            username=base
            n=1
            while User.objects.filter(username=username).exists():
                username=f"{base[:110]}{n}";n+=1
            user=User.objects.create_user(username=username,email=email)
        login(request,user,backend="django.contrib.auth.backends.ModelBackend")
        Wallet.objects.get_or_create(user=user)
        request.session["arn_rules_accepted"]=True
        return redirect(request.GET.get("next") or "products")
    return render(request,"marketplace.html",{"mode":"email_verify","email":email,"debug_code":request.session.pop("arn_debug_otp",None)})

def google_start(request):
    client=settings.ARN_GOOGLE_CLIENT_ID
    if not client:
        messages.error(request,"ورود گوگل هنوز تنظیم نشده است؛ شناسه OAuth در تنظیمات سرور موجود نیست.")
        return redirect("login")
    state=secrets.token_urlsafe(24);request.session["arn_google_state"]=state
    params={"client_id":client,"redirect_uri":request.build_absolute_uri("/auth/google/callback/"),"response_type":"code","scope":"openid email profile","state":state,"prompt":"select_account"}
    return redirect("https://accounts.google.com/o/oauth2/v2/auth?"+urlencode(params))

def google_callback(request):
    if request.GET.get("state")!=request.session.pop("arn_google_state",None):
        messages.error(request,"درخواست ورود گوگل معتبر نیست.");return redirect("login")
    code=request.GET.get("code")
    try:
        token=requests.post("https://oauth2.googleapis.com/token",data={"code":code,"client_id":settings.ARN_GOOGLE_CLIENT_ID,"client_secret":settings.ARN_GOOGLE_CLIENT_SECRET,"redirect_uri":request.build_absolute_uri("/auth/google/callback/"),"grant_type":"authorization_code"},timeout=15).json()
        info=requests.get("https://www.googleapis.com/oauth2/v3/userinfo",headers={"Authorization":"Bearer "+token["access_token"]},timeout=15).json()
        email=info.get("email","").lower()
        if not email or not info.get("email_verified"):raise ValueError("unverified")
        user=User.objects.filter(email__iexact=email).first()
        if not user:
            base=email.split("@")[0][:120];username=base;n=1
            while User.objects.filter(username=username).exists():username=f"{base[:110]}{n}";n+=1
            user=User.objects.create_user(username=username,email=email,first_name=info.get("given_name","")[:150],last_name=info.get("family_name","")[:150])
        login(request,user,backend="django.contrib.auth.backends.ModelBackend")
        Wallet.objects.get_or_create(user=user);request.session["arn_rules_accepted"]=True
        return redirect("products")
    except Exception:
        messages.error(request,"ورود گوگل ناموفق بود. تنظیمات OAuth و نشانی callback را بررسی کنید.")
        return redirect("login")

def wallet_page(request):
    if not request.user.is_authenticated:return redirect('login')
    if request.user.is_staff:
        if request.method=='POST':
            try:
                target=get_object_or_404(User,pk=int(request.POST.get('user_id')))
                amount=int(request.POST.get('amount')); direction=request.POST.get('direction')
                if amount<=0 or direction not in ('credit','debit'):raise ValueError()
                with transaction.atomic():
                    wallet,_=Wallet.objects.select_for_update().get_or_create(user=target)
                    if direction=='debit' and wallet.balance<amount:raise ValueError()
                    wallet.balance += amount if direction=='credit' else -amount
                    wallet.save(update_fields=['balance','updated'])
                    WalletTransaction.objects.create(wallet=wallet,kind='adjustment',amount=amount,direction=direction,description='اصلاح موجودی توسط مدیریت')
                messages.success(request,'تراکنش مدیریتی ثبت شد.')
            except Exception: messages.error(request,'اطلاعات نامعتبر است یا موجودی کافی نیست.')
        return render(request,'marketplace.html',{'mode':'wallet_admin','wallets':Wallet.objects.select_related('user').all()[:300],'users':User.objects.all()[:500]})
    wallet,_=Wallet.objects.get_or_create(user=request.user)
    return render(request,'marketplace.html',{'mode':'wallet','wallet':wallet,'transactions':wallet.transactions.select_related('order')[:100]})

def admin_wallet_adjust(request,user_id):
    if not request.user.is_staff:return redirect('login')
    if request.method=='POST':
        request.POST=request.POST.copy();request.POST['user_id']=str(user_id)
        return wallet_page(request)
    return redirect('/wallet/')


def seller_portal(request):
    if not request.user.is_authenticated:return redirect("login")
    vendor=Vendor.objects.filter(user=request.user).first()
    if request.method=="POST" and not vendor:
        name=request.POST.get("store_name","").strip();phone=request.POST.get("phone","").strip()
        if name and phone:
            vendor=Vendor.objects.create(user=request.user,store_name=name,phone=phone,description=request.POST.get("description",""))
            messages.success(request,"درخواست فروشندگی ثبت شد؛ پس از تأیید مدیریت می‌توانید محصول اضافه کنید.")
            return redirect("arn_seller")
    if request.method=="POST" and vendor and vendor.approved and request.POST.get("action")=="delete_product":
        product=get_object_or_404(Product,pk=request.POST.get("product_id"),vendor=vendor)
        product.delete();messages.success(request,"محصول حذف شد.")
    if request.method=="POST" and vendor and vendor.approved and request.POST.get("action")=="edit_product":
        product=get_object_or_404(Product,pk=request.POST.get("product_id"),vendor=vendor)
        try:
            product.title=request.POST.get("title",product.title).strip()
            product.description=request.POST.get("description",product.description)
            product.price=int(request.POST.get("price",product.price))
            product.stock=int(request.POST.get("stock",product.stock))
            product.active=request.POST.get("active")=="on"
            product.save()
            messages.success(request,"محصول ویرایش شد.")
        except Exception: messages.error(request,"اطلاعات ویرایش معتبر نیست.")
    if request.method=="POST" and vendor and vendor.approved and request.POST.get("action")=="add_product":
        try:
            cat=Category.objects.get(pk=int(request.POST.get("category")))
            Product.objects.create(category=cat,vendor=vendor,title=request.POST.get("title","").strip(),description=request.POST.get("description",""),price=int(request.POST.get("price")),stock=int(request.POST.get("stock",0)),image_url=request.POST.get("image_url",""),active=True)
            messages.success(request,"محصول ثبت شد.")
        except Exception:
            messages.error(request,"اطلاعات محصول یا دسته‌بندی معتبر نیست.")
    return render(request,"marketplace.html",{"mode":"seller","vendor":vendor,"categories":Category.objects.filter(active=True),"products":vendor.products.all() if vendor else []})

@require_http_methods(["GET","POST"])
def chat_page(request):
    if not request.user.is_authenticated:return redirect("login")
    if request.method=="POST":
        body=request.POST.get("body","").strip()
        if body:ChatMessage.objects.create(user=request.user,body=body)
        return redirect("arn_chat")
    if request.user.is_staff:
        selected=User.objects.filter(pk=request.GET.get("user")).first() if request.GET.get("user") else None
        qs=ChatMessage.objects.select_related("user").order_by("created")
        if selected:qs=qs.filter(user=selected)
        return render(request,"marketplace.html",{"mode":"chat","chat_messages":qs[:300],"chat_users":User.objects.filter(arn_chat_messages__isnull=False).distinct(),"selected_user":selected})
    qs=ChatMessage.objects.filter(user=request.user)
    qs.filter(sender_is_admin=True,read=False).update(read=True)
    return render(request,"marketplace.html",{"mode":"chat","chat_messages":qs[:200]})

@require_http_methods(["POST"])
def admin_chat_reply(request,user_id):
    if not request.user.is_staff:return redirect("login")
    user=get_object_or_404(User,pk=user_id)
    body=request.POST.get("body","").strip()
    if body:ChatMessage.objects.create(user=user,sender_is_admin=True,body=body)
    return redirect(f"/chat/?user={user.pk}")

def my_orders(request):
    if not request.user.is_authenticated:return redirect("login")
    orders=Order.objects.filter(user=request.user).prefetch_related("lines","status_events")
    return render(request,"marketplace.html",{"mode":"orders","orders":orders})

def order_track(request,order_id):
    if not request.user.is_authenticated:return redirect("login")
    order=get_object_or_404(Order.objects.prefetch_related("status_events","lines"),pk=order_id)
    if order.user_id!=request.user.id and not request.user.is_staff:
        messages.error(request,"دسترسی به این سفارش ندارید.");return redirect("arn_orders")
    return render(request,"marketplace.html",{"mode":"track","order":order})

@transaction.atomic
def record_successful_sale(order):
    # Called only after gateway verification. Seller receives net after the 5% ARN fee.
    lines=list(order.lines.select_related("vendor").all())
    original_total=sum(line.unit_price*line.quantity for line in lines)
    discount_left=order.discount
    for index,line in enumerate(lines):
        gross=line.unit_price*line.quantity
        discount_share=discount_left if index==len(lines)-1 else (order.discount*gross//original_total if original_total else 0)
        discount_left=max(0,discount_left-discount_share)
        if not line.vendor_id:continue
        sale_gross=max(0,gross-discount_share)
        fee=(sale_gross*5+50)//100
        net=sale_gross-fee
        wallet,_=Wallet.objects.select_for_update().get_or_create(user=line.vendor.user)
        if not WalletTransaction.objects.filter(wallet=wallet,order=order,kind="sale",description__contains=f"line:{line.pk}").exists():
            wallet.balance+=net;wallet.save(update_fields=["balance","updated"])
            WalletTransaction.objects.create(wallet=wallet,kind="sale",amount=sale_gross,direction="credit",gross_amount=sale_gross,commission_amount=fee,order=order,description=f"فروش ناخالص محصول {line.product_name} · line:{line.pk}")
            if fee:
                WalletTransaction.objects.create(wallet=wallet,kind="commission",amount=fee,direction="debit",gross_amount=sale_gross,commission_amount=fee,order=order,description=f"کمیسیون ۵٪ ARN · line:{line.pk}")
