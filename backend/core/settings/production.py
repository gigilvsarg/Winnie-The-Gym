from .base import *
from .utils import csv_list

DEBUG = False

ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=csv_list)

CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', cast=csv_list)

STATIC_ROOT = BASE_DIR / 'staticfiles'
