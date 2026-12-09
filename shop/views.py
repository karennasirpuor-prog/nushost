from django.shortcuts import render,get_object_or_404,redirect
from django.contrib import messages
from django.db import transaction, models
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_http_methods
from .models import Category,Product,Order,OrderLine,AdPlacement,AdRequest

def home(request):
    # Storefront browsing is public; authentication is required only at checkout.
    return redirect('products')

@require_http_methods(['GET','POST'])
def register(request):
    if request.user.is_authenticated:
        return redirect('rules' if not request.session.get('arn_rules_accepted') else 'products')
    error=''
    if request.method=='POST':
        full_name=request.POST.get('full_name','').strip()
        username=request.POST.get('username','').strip()
        password=request.POST.get('password','')
        confirm=request.POST.get('confirm_password','')
        if not full_name or not username or not password:
            error='لطفاً همه فیلدها را کامل کنید.'
        elif password != confirm:
            error='تکرار رمز عبور با رمز اصلی یکسان نیست.'
        elif User.objects.filter(username=username).exists():
            error='این نام کاربری قبلاً ثبت شده است.'
        else:
            try:
                validate_password(password)
                user=User.objects.create_user(username=username,password=password,first_name=full_name[:150])
                login(request,user)
                request.session['arn_rules_accepted']=False
                return redirect('rules')
            except ValidationError as exc:
                error=' '.join(exc.messages)
    return render(request,'page.html',{'mode':'register','error':error})

@require_http_methods(['GET','POST'])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('rules' if not request.session.get('arn_rules_accepted') else 'products')
    error=''
    if request.method=='POST':
        user=authenticate(request,username=request.POST.get('username','').strip(),password=request.POST.get('password',''))
        if user:
            login(request,user)
            request.session['arn_rules_accepted']=False
            return redirect('rules')
        error='نام کاربری یا رمز عبور اشتباه است.'
    return render(request,'page.html',{'mode':'login','error':error})

def logout_view(request):
    logout(request)
    return redirect('login')

@require_http_methods(['GET','POST'])
def rules(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.method=='POST' and request.POST.get('accept')=='yes':
        request.session['arn_rules_accepted']=True
        return redirect('products')
    return render(request,'page.html',{'mode':'rules'})

def _require_shop_access(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if not request.session.get('arn_rules_accepted'):
        return redirect('rules')
    return None

def products(request):
    qs=Product.objects.filter(active=True)
    q=request.GET.get('q','').strip()
    cat=request.GET.get('category','')
    if q: qs=qs.filter(title__icontains=q)
    if cat: qs=qs.filter(category__slug=cat)
    return render(request,'page.html',{'heading':'محصولات ARN','products':qs,'categories':Category.objects.filter(active=True),'mode':'products'})

def detail(request,slug):
    return render(request,'page.html',{'product':get_object_or_404(Product,slug=slug,active=True),'mode':'detail'})

def cart(request):
    items=[];total=0
    for key,qty in request.session.get('cart',{}).items():
        p=Product.objects.filter(pk=key,active=True).first()
        if p:items.append((p,int(qty)));total+=p.price*int(qty)
    return render(request,'page.html',{'items':items,'total':total,'mode':'cart'})

def add(request,pk):
    if request.method=='POST':
        p=get_object_or_404(Product,pk=pk,active=True)
        c=request.session.get('cart',{})
        c[str(pk)]=min(int(c.get(str(pk),0))+1,p.stock)
        request.session['cart']=c
        messages.success(request,'به سبد خرید اضافه شد.')
    return redirect('cart')

@transaction.atomic
def checkout(request):
    gate=_require_shop_access(request)
    if gate:return gate
    c=request.session.get('cart',{})
    if request.method=='POST':
        name=request.POST.get('name','').strip()
        mobile=request.POST.get('mobile','').strip()
        address=request.POST.get('address','').strip()
        ps=list(Product.objects.select_for_update().filter(pk__in=c.keys(),active=True))
        if not(name and mobile and address and c) or len(ps)!=len(c) or any(p.stock<int(c[str(p.pk)]) for p in ps):
            messages.error(request,'اطلاعات یا موجودی سبد معتبر نیست.')
        else:
            total=sum(p.price*int(c[str(p.pk)]) for p in ps)
            from .models import Coupon,OrderLine
            coupon=None;discount=0
            code=request.POST.get('coupon','').strip()
            if code:
                coupon=Coupon.objects.filter(code__iexact=code).first()
                if not coupon:
                    messages.error(request,'کد تخفیف معتبر نیست.')
                    return render(request,'page.html',{'mode':'checkout'})
                discount=coupon.discount_for(total)
                if not discount:
                    messages.error(request,'کد تخفیف قابل استفاده نیست.')
                    return render(request,'page.html',{'mode':'checkout'})
            if request.POST.get('payment_method')=='wallet':
                from .marketplace_models import Wallet
                buyer_wallet,_=Wallet.objects.select_for_update().get_or_create(user=request.user)
                if buyer_wallet.balance < total-discount:
                    messages.error(request,'موجودی کیف پول کافی نیست؛ ابتدا موجودی را از مدیریت دریافت کنید.')
                    return render(request,'page.html',{'mode':'checkout'})
            o=Order.objects.create(user=request.user,name=name,mobile=mobile,address=address,total=total-discount,discount=discount,coupon=coupon,stock_reserved=True)
            from .marketplace_models import OrderStatusEvent
            OrderStatusEvent.objects.create(order=o,status=o.status,changed_by=request.user,note='سفارش ثبت شد.')
            for p in ps:
                n=int(c[str(p.pk)])
                OrderLine.objects.create(order=o,product=p,vendor=p.vendor,product_name=p.title,unit_price=p.price,quantity=n)
                p.stock-=n;p.save(update_fields=['stock'])
            if request.POST.get('payment_method')=='wallet':
                from .marketplace_models import Wallet,WalletTransaction
                from .marketplace_views import record_successful_sale
                wallet,_=Wallet.objects.select_for_update().get_or_create(user=request.user)
                if wallet.balance < o.total:
                    messages.error(request,'موجودی کیف پول برای این سفارش کافی نیست.')
                    return render(request,'page.html',{'mode':'checkout'})
                wallet.balance-=o.total;wallet.save(update_fields=['balance','updated'])
                WalletTransaction.objects.create(wallet=wallet,kind='withdrawal',amount=o.total,direction='debit',order=o,description=f'پرداخت سفارش #{o.pk}')
                o.payment_status='paid';o.stock_reserved=False;o.save(update_fields=['payment_status','stock_reserved'])
                record_successful_sale(o)
                if o.coupon_id:
                    from .models import Coupon
                    Coupon.objects.filter(pk=o.coupon_id).update(used_count=models.F('used_count')+1)
                request.session['cart']={}
                return render(request,'page.html',{'mode':'thanks','order':o})
            from .payment_views import start_payment
            response=start_payment(request,o)
            if response.status_code in (301,302):request.session['cart']={}
            return response
    return render(request,'page.html',{'mode':'checkout'})

def advertise(request):
    gate=_require_shop_access(request)
    if gate:return gate
    if request.method=='POST':
        try:
            pl=AdPlacement.objects.get(pk=int(request.POST.get('placement')),active=True)
            AdRequest.objects.create(advertiser=request.POST.get('advertiser','').strip(),mobile=request.POST.get('mobile','').strip(),target=request.POST.get('target',''),image_url=request.POST.get('image_url',''),placement=pl,days=max(1,min(90,int(request.POST.get('days',7)))))
            messages.success(request,'درخواست ثبت شد و پس از بررسی مدیریت اطلاع داده می‌شود.')
            return redirect('advertise')
        except (ValueError,AdPlacement.DoesNotExist):
            messages.error(request,'جایگاه معتبر نیست.')
    return render(request,'page.html',{'placements':AdPlacement.objects.filter(active=True),'mode':'advertise'})
