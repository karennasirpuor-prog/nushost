from django.urls import path
from .manager_api import manager_api
urlpatterns=[path('<str:resource>/',manager_api,name='manager_api')]
