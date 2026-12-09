from django.contrib import admin
from django.urls import path
from shop import views
urlpatterns=[path('admin/',admin.site.urls),path('',views.home,name='home'),path('products/',views.products,name='products'),path('product/<slug:slug>/',views.detail,name='detail'),path('cart/',views.cart,name='cart'),path('add/<int:pk>/',views.add,name='add'),path('checkout/',views.checkout,name='checkout'),path('advertise/',views.advertise,name='advertise')]
