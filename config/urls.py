from django.urls import path, include
from django.contrib import admin
from shop import views
from shop import marketplace_views as mp
from shop.payment_views import zibal_callback
from shop.sms_api import next_message, message_result
from shop.manager_api_urls import urlpatterns as manager_api_urls

urlpatterns=[
    path('admin/',admin.site.urls),
    path('auth/email/',mp.request_email_code,name='arn_email_login'),
    path('auth/email/verify/',mp.verify_email_code,name='arn_verify_email'),
    path('auth/google/',mp.google_start,name='arn_google_start'),
    path('auth/google/callback/',mp.google_callback,name='arn_google_callback'),
    path('wallet/',mp.wallet_page,name='arn_wallet'),
    path('admin/wallet/<int:user_id>/adjust/',mp.admin_wallet_adjust,name='arn_admin_wallet_adjust'),
    path('seller/',mp.seller_portal,name='arn_seller'),
    path('chat/',mp.chat_page,name='arn_chat'),
    path('chat/reply/<int:user_id>/',mp.admin_chat_reply,name='arn_chat_reply'),
    path('orders/',mp.my_orders,name='arn_orders'),
    path('orders/<int:order_id>/',mp.order_track,name='arn_order_track'),
    path('api/sms/next/', next_message, name='arn_sms_next'),
    path('api/sms/result/', message_result, name='arn_sms_result'),
    path('',views.home,name='home'),
    path('register/',views.register,name='register'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),
    path('rules/',views.rules,name='rules'),
    path('products/',views.products,name='products'),
    # <str:slug> accepts Persian Unicode slugs; Django's <slug:slug> is ASCII-only.
    path('product/<str:slug>/',views.detail,name='detail'),
    path('cart/',views.cart,name='cart'),
    path('add/<int:pk>/',views.add,name='add'),
    path('checkout/',views.checkout,name='checkout'),
    path('advertise/',views.advertise,name='advertise'),
    path('payment/zibal/callback/',zibal_callback,name='zibal_callback'),
]
# Keep the catch-all manager route last so it cannot shadow storefront URLs.
urlpatterns += [path('api/manager/', include(manager_api_urls))]
