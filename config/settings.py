import os
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR=Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR/'.env')
SECRET_KEY=os.getenv('DJANGO_SECRET_KEY','dev-only-change-me')
DEBUG=os.getenv('DJANGO_DEBUG','False').lower() in ('1','true','yes')
ALLOWED_HOSTS=[x.strip() for x in os.getenv('DJANGO_ALLOWED_HOSTS','127.0.0.1,localhost').split(',')]
INSTALLED_APPS=['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','shop']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='config.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION='config.wsgi.application'
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
LANGUAGE_CODE='fa'; TIME_ZONE='Asia/Tehran'; USE_I18N=True; USE_TZ=True
STATIC_URL='static/'; STATICFILES_DIRS=[BASE_DIR/'static']; STATIC_ROOT=BASE_DIR/'staticfiles'
MEDIA_URL='media/'; MEDIA_ROOT=BASE_DIR/'media'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
ZIBAL_MERCHANT=os.getenv('ZIBAL_MERCHANT',''); SMS_API_KEY=os.getenv('SMS_API_KEY',''); SMS_API_URL=os.getenv('SMS_API_URL',''); SMS_SENDER=os.getenv('SMS_SENDER',''); ARN_MANAGER_TOKEN=os.getenv('ARN_MANAGER_TOKEN','')
ARN_SMS_GATEWAY_ENABLED=os.getenv('ARN_SMS_GATEWAY_ENABLED','False').lower() in ('1','true','yes')
ARN_SMS_DEVICE_TOKEN=os.getenv('ARN_SMS_DEVICE_TOKEN','')

# Email OTP delivery (configure SMTP in production; console backend is for local development).
EMAIL_BACKEND=os.getenv('EMAIL_BACKEND','django.core.mail.backends.console.EmailBackend' if DEBUG else 'django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST=os.getenv('EMAIL_HOST','')
EMAIL_PORT=int(os.getenv('EMAIL_PORT','587'))
EMAIL_HOST_USER=os.getenv('EMAIL_HOST_USER','')
EMAIL_HOST_PASSWORD=os.getenv('EMAIL_HOST_PASSWORD','')
EMAIL_USE_TLS=os.getenv('EMAIL_USE_TLS','True').lower() in ('1','true','yes')
DEFAULT_FROM_EMAIL=os.getenv('DEFAULT_FROM_EMAIL','ARN <no-reply@arnshop.com>')
ARN_GOOGLE_CLIENT_ID=os.getenv('ARN_GOOGLE_CLIENT_ID','')
ARN_GOOGLE_CLIENT_SECRET=os.getenv('ARN_GOOGLE_CLIENT_SECRET','')
