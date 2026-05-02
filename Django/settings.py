import os
from pathlib import Path
from datetime import timedelta
from sshtunnel import SSHTunnelForwarder
from decouple import config
from corsheaders.defaults import default_headers
from django.core.exceptions import ImproperlyConfigured
import datetime
import random
import socket

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

def get_env_variable(var_name):
    try:
        return config(var_name)
    except KeyError:
        error_msg = f"Environment variable '{var_name}' is not set."
        raise ImproperlyConfigured(error_msg)

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-oqdrn*4-5kz2rw021*s251yw(3cft)81ztwn!w!^-sy!16%0bd'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['*']


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'transaction'
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'Django.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'Django.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

# RDS settings...

def get_available_port():
    while True:
        # Generate a random 4-digit port number (between 1024 and 9999)
        port = random.randint(1024, 9999)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                # Try binding to the port
                s.bind(('', port))
                # If binding succeeds, the port is available
                return port
            except OSError:
                # Port is already in use, try another one
                continue

# Example usage
available_port = get_available_port()

host = get_env_variable('DB_HOST')
db_schema = get_env_variable("DB_SCHEMA")
user = get_env_variable('DB_USER')
passwd = get_env_variable('DB_PASSWORD')

# RDS settings...
try:
    tunnel = SSHTunnelForwarder((get_env_variable('SSH_ADDRESS'), 22), ssh_pkey=get_env_variable('SSH_TUNNEL_KEY'),
                                ssh_username=get_env_variable('SSH_USERNAME'),
                                remote_bind_address=(get_env_variable('REMOTE_ADDRESS'), int(get_env_variable('DB_PORT'))),
                                local_bind_address=(host, available_port))
    tunnel.start()
except Exception as e:
    print(f"\nError in creating tunnel: {e}")

print("\nDajngoDateTime: ",datetime.datetime.now(),"\n")

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': db_schema,
        'USER': user,
        'PASSWORD': passwd,
        'HOST': host,
        'PORT': available_port,
        'OPTIONS': {
            'init_command': 'SET max_execution_time=10000000'  # In milliseconds
        },
    },
}

# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND")

CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Asia/Kolkata'