from django.db import models
from django.utils.text import slugify
class Category(models.Model):
 title=models.CharField(max_length=100); slug=models.SlugField(unique=True,blank=True); active=models.BooleanField(default=True)
 def save(self,*a,**k):
  if not self.slug:self.slug=slugify(self.title,allow_unicode=True)
  super().save(*a,**k)
 def __str__(self):return self.title
class Product(models.Model):
 category=models.ForeignKey(Category,on_delete=models.PROTECT); title=models.CharField(max_length=160); slug=models.SlugField(unique=True,blank=True); description=models.TextField(blank=True); price=models.PositiveBigIntegerField(); stock=models.PositiveIntegerField(default=0); image_url=models.URLField(blank=True); active=models.BooleanField(default=True); bestseller=models.BooleanField(default=False)
 def save(self,*a,**k):
  if not self.slug:self.slug=slugify(self.title,allow_unicode=True)
  super().save(*a,**k)
 def __str__(self):return self.title
class Order(models.Model):
 STATUS=[('new','جدید'),('preparing','درحال آماده‌سازی'),('sent','ارسال‌شده'),('delivered','تحویل‌شده'),('cancelled','لغوشده')]
 name=models.CharField(max_length=120); mobile=models.CharField(max_length=20); address=models.TextField(); total=models.PositiveBigIntegerField(); status=models.CharField(max_length=20,choices=STATUS,default='new'); created=models.DateTimeField(auto_now_add=True)
class OrderLine(models.Model):
 order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='lines'); product_name=models.CharField(max_length=160); unit_price=models.PositiveBigIntegerField(); quantity=models.PositiveIntegerField()
class AdPlacement(models.Model):
 name=models.CharField(max_length=100); weekly_price=models.PositiveIntegerField(default=50000); active=models.BooleanField(default=True)
 def __str__(self):return self.name
class AdRequest(models.Model):
 STATE=[('pending','در انتظار بررسی'),('approved','تأییدشده'),('rejected','ردشده')]
 advertiser=models.CharField(max_length=120); mobile=models.CharField(max_length=20); target=models.URLField(); image_url=models.URLField(); placement=models.ForeignKey(AdPlacement,on_delete=models.PROTECT); days=models.PositiveIntegerField(default=7); status=models.CharField(max_length=20,choices=STATE,default='pending'); created=models.DateTimeField(auto_now_add=True)
