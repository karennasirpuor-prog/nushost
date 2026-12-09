from django.contrib import admin
from django.urls import path, include
from shop import views
from shop.payment_views import zibal_callback
from shop.sms_api import next_message, message_result
from shop.manager_api_urls import urlpatterns as manager_api_urls

urlpatterns=[
    path('admin/', admin.site.urls),
    path('api/sms/next/', next_message, name='arn_sms_next'),
    path('api/sms/result/', message_result, name='arn_sms_result'),
    path('',views.home,name='home'),
    path('register/',views.register,name='register'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),
    path('rules/',views.rules,name='rules'),
    path('products/',views.products,name='products'),
    path('product/<slug:slug>/',views.detail,name='detail'),
    path('cart/',views.cart,name='cart'),
    path('orders/',views.my_orders,name='my_orders'),
    path('add/<int:pk>/',views.add,name='add'),
    path('checkout/',views.checkout,name='checkout'),
    path('advertise/',views.advertise,name='advertise'),
    path('payment/zibal/callback/',zibal_callback,name='zibal_callback'),
]
# Keep the catch-all manager route last so it cannot shadow /products/, /cart/, etc.
urlpatterns += [path('api/manager/', include(manager_api_urls))]
