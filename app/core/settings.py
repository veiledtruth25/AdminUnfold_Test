"""
Konfigurasi Django untuk project Admin Dashboard dengan Role-Based Access Control
"""
import os
from pathlib import Path
from django.urls import reverse_lazy
from django.templatetags.static import static

BASE_DIR = Path(__file__).resolve().parent.parent

# Konfigurasi keamanan - JANGAN gunakan di production!
SECRET_KEY = 'django-insecure-!)$+m!n7$%&yw0zyfz#u8j3hjo02_l1#4*ki!4t5phq02vh65a'
DEBUG = True
ALLOWED_HOSTS = []

# Aplikasi yang terpasang
INSTALLED_APPS = [
    # Django Unfold harus di atas django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.inlines",
    "unfold.contrib.import_export",
    "unfold.contrib.guardian",
    "unfold.contrib.simple_history",
    "unfold.contrib.location_field",
    "unfold.contrib.constance",

    # Django default apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Custom apps
    'core',
    'users',
    'roles',
]

# Konfigurasi Django Unfold
UNFOLD = {
    "SITE_TITLE": "Admin Dashboard",
    "SITE_HEADER": "Admin Dashboard",
    "SITE_URL": "/",
    "SITE_SYMBOL": "speed",
    "SHOW_HISTORY": True,
    "ENVIRONMENT": "core.views.environment_callback",
    "DASHBOARD_CALLBACK": "core.views.dashboard_callback",
    "STYLES": [
        lambda request: static("css/role-switcher.css"),
    ],
    "SCRIPTS": [
        lambda request: static("js/role-switcher.js"),
    ],
    "COLORS": {
        "primary": {
            "50": "250 245 255",
            "100": "243 232 255",
            "200": "233 213 255",
            "300": "216 180 254",
            "400": "192 132 252",
            "500": "168 85 247",
            "600": "147 51 234",
            "700": "126 34 206",
            "800": "107 33 168",
            "900": "88 28 135",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        # Navigasi dinamis berdasarkan permission role user
        "navigation": lambda request: __import__('core.utils.navigation', fromlist=['get_navigation_for_request']).get_navigation_for_request(request),
    },
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.RoleSessionMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'core' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'core.context_processors.role_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

# Konfigurasi database PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get("DB_NAME"),
        'USER': os.environ.get("DB_USER"),
        'PASSWORD': os.environ.get("DB_PASSWORD"),
        'HOST': os.environ.get("DB_HOST"),
        'PORT': os.environ.get("DB_PORT"),
    }
}

# Custom User Model
AUTH_USER_MODEL = 'users.User'

# Backend autentikasi custom untuk role-based permissions
AUTHENTICATION_BACKENDS = [
    'core.backends.RolePermissionBackend',
]

# Validasi password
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

# Internasionalisasi
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATICFILES_DIRS = [
    BASE_DIR / 'core' / 'static',
]

# Tipe field primary key default
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
