from decouple import config
from datetime import timedelta
import os
# ---------------------------------------
# Environment variables
#
SECRET_KEY = config('CRM_SECRET_KEY', cast=str)
ENV_ID = config('CRM_ENV_ID', cast=str)


# ---------------------------------------
# Django REST Framework settings
#

REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ), 
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE" : 10, 

}

# ---------------------------------------
# Simple JWT configuration
#

SIMPLE_JWT =  {
    "ACCESS_TOKEN_LIFETIME" : timedelta(minutes=15), 
    "REFRESH_TOKEN_LIFETIME" : timedelta(days=1), 
}

CACHES = {
    "default" : {
        "BACKEND": "django_redis.cache.RedisCache", 
        "LOCATION": os.environ.get(
            "BLOG_REDIS_URL", 
            "redis://localhost:6379/0",
        ),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient", 
        },
    },
}
CELERY_BROKER_URL = os.getenv(
    "BLOG_REDIS_URL", 
    "redis://localhost:6379/0"
)
CELERY_TASK_IGNORE_RESULT=True
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = "blog-api@example.com"