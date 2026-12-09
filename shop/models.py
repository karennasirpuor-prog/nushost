from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.utils import timezone

class Category(models.Model):
 title=models.CharField(max_length=100); slug=models.SlugField(unique=True,blank=True); active=models.BooleanField(default=True)
 def save(self,*a,**k):
  if not self.slug:self.slug=slugify(self.title,allow_unicode=True)
  super().save(*a,**k)
 def __str__(self):return self.title

class Vendor(models.Model):
 user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='arn_vendor')
 store_name=models.CharField(max_length=160); phone=models.CharField(max_length=20); description=models.TextField(blank=True)
 approved=models.BooleanField(default=False); commission_percent=models.DecimalField(max_digits=5,decimal_places=2,default=5); created=models.DateTimeField(auto_now_add=True)
 def __str__(self):return self.store_name

class Product(models.Model):
 category=models.ForeignKey(Category,on_delete=models.PROTECT); vendor=models.ForeignKey(Vendor,on_delete=models.SET_NULL,null=True,blank=True,related_name='products')
 title=models.CharField(max_length=160); slug=models.SlugField(unique=True,blank=True); description=models.TextField(blank=True); price=models.PositiveBigIntegerField()
 stock=models.PositiveIntegerField(default=0); image_url=models.URLField(blank=True); images=models.JSONField(default=list,blank=True); variants=models.JSONField(default=list,blank=True)
 specifications=models.JSONField(default=dict,blank=True); active=models.BooleanField(default=True); bestseller=models.BooleanField(default=False)
 created=models.DateTimeField(auto_now_add=True); updated=models.DateTimeField(auto_now=True)
 def save(self,*a,**k):
  if not self.slug:self.slug=slugify(self.title,allow_unicode=True)
  super().save(*a,**k)
 def __str__(self):return self.title

class CustomerAddress(models.Model):
 user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='arn_addresses'); title=models.CharField(max_length=80,default='خانه')
 recipient=models.CharField(max_length=120); mobile=models.CharField(max_length=20); province=models.CharField(max_length=80,blank=True)
 city=models.CharField(max_length=80); postal_code=models.CharField(max_length=20,blank=True); address=models.TextField(); is_default=models.BooleanField(default=False)

class Coupon(models.Model):
 code=models.CharField(max_length=40,unique=True); percent=models.PositiveSmallIntegerField(default=0); amount=models.PositiveBigIntegerField(default=0)
 minimum_order=models.PositiveBigIntegerField(default=0); max_uses=models.PositiveIntegerField(default=0); used_count=models.PositiveIntegerField(default=0)
 starts_at=models.DateTimeField(null=True,blank=True); expires_at=models.DateTimeField(null=True,blank=True); active=models.BooleanField(default=True)
 def discount_for(self,total):
  now=timezone.now()
  if not self.active or (self.starts_at and now<self.starts_at) or (self.expires_at and now>self.expires_at):return 0
  if total<self.minimum_order or (self.max_uses and self.used_count>=self.max_uses):return 0
  return min(total,self.amount or total*self.percent//100)

class Order(models.Model):
 STATUS=[('making','در حال ساخت'),('packing','در حال بسته‌بندی'),('shipping','در حال ارسال'),('arrived','به مقصد رسیده'),('delivered','تحویل‌شده')]
 PAYMENT=[('unpaid','پرداخت‌نشده'),('pending','در انتظار پرداخت'),('paid','پرداخت‌شده'),('failed','ناموفق'),('refunded','مستردشده')]
 user=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name='arn_orders')
 name=models.CharField(max_length=120); mobile=models.CharField(max_length=20); address=models.TextField(); total=models.PositiveBigIntegerField(); discount=models.PositiveBigIntegerField(default=0)
 coupon=models.ForeignKey(Coupon,on_delete=models.SET_NULL,null=True,blank=True); status=models.CharField(max_length=20,choices=STATUS,default='making')
 payment_status=models.CharField(max_length=20,choices=PAYMENT,default='unpaid'); tracking_code=models.CharField(max_length=80,blank=True); stock_reserved=models.BooleanField(default=False); created=models.DateTimeField(auto_now_add=True)

class OrderLine(models.Model):
 order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='lines'); product=models.ForeignKey(Product,on_delete=models.SET_NULL,null=True,blank=True)
 vendor=models.ForeignKey(Vendor,on_delete=models.SET_NULL,null=True,blank=True); product_name=models.CharField(max_length=160)
 unit_price=models.PositiveBigIntegerField(); quantity=models.PositiveIntegerField(); variant=models.JSONField(default=dict,blank=True)

class Payment(models.Model):
 STATUS=[('created','ایجادشده'),('paid','موفق'),('failed','ناموفق'),('refunded','مستردشده')]
 order=models.ForeignKey(Order,on_delete=models.PROTECT,related_name='payments'); amount_rial=models.PositiveBigIntegerField(); gateway=models.CharField(max_length=40,default='zibal')
 authority=models.CharField(max_length=100,blank=True,db_index=True); reference_id=models.CharField(max_length=100,blank=True)
 status=models.CharField(max_length=20,choices=STATUS,default='created'); raw_response=models.JSONField(default=dict,blank=True)
 created=models.DateTimeField(auto_now_add=True); verified_at=models.DateTimeField(null=True,blank=True)

class AdPlacement(models.Model):
 name=models.CharField(max_length=100); weekly_price=models.PositiveIntegerField(default=50000); active=models.BooleanField(default=True)
 def __str__(self):return self.name

class AdRequest(models.Model):
 STATE=[('pending','در انتظار بررسی'),('approved','تأییدشده'),('rejected','ردشده'),('active','فعال'),('expired','منقضی‌شده')]
 advertiser=models.CharField(max_length=120); mobile=models.CharField(max_length=20); target=models.URLField(); image_url=models.URLField()
 placement=models.ForeignKey(AdPlacement,on_delete=models.PROTECT); days=models.PositiveIntegerField(default=7); status=models.CharField(max_length=20,choices=STATE,default='pending')
 price=models.PositiveBigIntegerField(default=0); paid=models.BooleanField(default=False); starts_at=models.DateTimeField(null=True,blank=True); ends_at=models.DateTimeField(null=True,blank=True)
 impressions=models.PositiveBigIntegerField(default=0); clicks=models.PositiveBigIntegerField(default=0); created=models.DateTimeField(auto_now_add=True)
 @property
 def ctr(self):return round(self.clicks*100/self.impressions,2) if self.impressions else 0

class StoreSetting(models.Model):
 key=models.CharField(max_length=80,unique=True); value=models.TextField(blank=True); secret=models.BooleanField(default=False); updated=models.DateTimeField(auto_now=True)


# Register SMS queue model with Django's model discovery.
from .sms_models import SmsMessage


class Wallet(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='arn_wallet')
    balance=models.PositiveBigIntegerField(default=0)
    updated=models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"کیف پول {self.user.username}"

class WalletTransaction(models.Model):
    KIND=[('credit','واریز'),('debit','برداشت'),('commission','کارمزد ARN'),('refund','بازگشت وجه')]
    wallet=models.ForeignKey(Wallet,on_delete=models.PROTECT,related_name='transactions')
    order=models.ForeignKey(Order,on_delete=models.SET_NULL,null=True,blank=True,related_name='wallet_transactions')
    kind=models.CharField(max_length=20,choices=KIND)
    amount=models.PositiveBigIntegerField()
    description=models.CharField(max_length=240,blank=True)
    created=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['-created']
    def __str__(self):
        return f"{self.wallet.user.username} · {self.get_kind_display()} · {self.amount}"
