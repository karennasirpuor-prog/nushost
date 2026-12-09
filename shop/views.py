from django.shortcuts import render,get_object_or_404,redirect
from django.contrib import messages
from django.db import transaction
from .models import Category,Product,Order,OrderLine,AdPlacement,AdRequest
def home(request):return render(request,'page.html',{'heading':'سادگی اصیل، ساخته‌شده برای ماندگاری','categories':Category.objects.filter(active=True),'products':Product.objects.filter(active=True)[:8],'bestsellers':Product.objects.filter(active=True,bestseller=True)[:4],'mode':'home'})
def products(request):
 qs=Product.objects.filter(active=True);q=request.GET.get('q','').strip();cat=request.GET.get('category','')
 if q:qs=qs.filter(title__icontains=q)
 if cat:qs=qs.filter(category__slug=cat)
 return render(request,'page.html',{'heading':'محصولات ARN','products':qs,'categories':Category.objects.filter(active=True),'mode':'products'})
def detail(request,slug):return render(request,'page.html',{'product':get_object_or_404(Product,slug=slug,active=True),'mode':'detail'})
def cart(request):
 items=[];total=0
 for key,qty in request.session.get('cart',{}).items():
  p=Product.objects.filter(pk=key,active=True).first()
  if p:items.append((p,int(qty)));total+=p.price*int(qty)
 return render(request,'page.html',{'items':items,'total':total,'mode':'cart'})
def add(request,pk):
 if request.method=='POST':
  p=get_object_or_404(Product,pk=pk,active=True);c=request.session.get('cart',{});c[str(pk)]=min(int(c.get(str(pk),0))+1,p.stock);request.session['cart']=c;messages.success(request,'به سبد خرید اضافه شد.')
 return redirect('cart')
@transaction.atomic
def checkout(request):
 c=request.session.get('cart',{})
 if request.method=='POST':
  name=request.POST.get('name','').strip();mobile=request.POST.get('mobile','').strip();address=request.POST.get('address','').strip();ps=list(Product.objects.select_for_update().filter(pk__in=c.keys(),active=True))
  if not(name and mobile and address and c) or len(ps)!=len(c) or any(p.stock<int(c[str(p.pk)]) for p in ps):messages.error(request,'اطلاعات یا موجودی سبد معتبر نیست.')
  else:
   total=sum(p.price*int(c[str(p.pk)]) for p in ps);o=Order.objects.create(name=name,mobile=mobile,address=address,total=total)
   for p in ps:
    n=int(c[str(p.pk)]);OrderLine.objects.create(order=o,product_name=p.title,unit_price=p.price,quantity=n);p.stock-=n;p.save(update_fields=['stock'])
   request.session['cart']={};return render(request,'page.html',{'order':o,'mode':'thanks'})
 return render(request,'page.html',{'mode':'checkout'})
def advertise(request):
 if request.method=='POST':
  try:
   pl=AdPlacement.objects.get(pk=int(request.POST.get('placement')),active=True);AdRequest.objects.create(advertiser=request.POST.get('advertiser','').strip(),mobile=request.POST.get('mobile','').strip(),target=request.POST.get('target',''),image_url=request.POST.get('image_url',''),placement=pl,days=max(1,min(90,int(request.POST.get('days',7)))));messages.success(request,'درخواست ثبت شد و پس از بررسی مدیریت اطلاع داده می‌شود.');return redirect('advertise')
  except (ValueError,AdPlacement.DoesNotExist):messages.error(request,'جایگاه معتبر نیست.')
 return render(request,'page.html',{'placements':AdPlacement.objects.filter(active=True),'mode':'advertise'})
