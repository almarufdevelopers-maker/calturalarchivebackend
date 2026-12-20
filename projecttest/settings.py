from pathlib import Path
from dotenv import load_dotenv
import os
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env (if present)
load_dotenv(BASE_DIR / ".env")


def env_list(name, default=""):
    """Read a comma-separated environment variable into a list."""
    return [v.strip() for v in os.getenv(name, default).split(",") if v.strip()]


# ──────────────────────────────────────────────
# Core
# ──────────────────────────────────────────────
# Default is False (safe). For local development add DEBUG=True to your .env file.
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "django-insecure-local-dev-only"
    else:
        raise RuntimeError("SECRET_KEY environment variable is required when DEBUG is False.")

# Render sets RENDER_EXTERNAL_HOSTNAME automatically, so the live hostname is always allowed
RENDER_HOST = os.getenv("RENDER_EXTERNAL_HOSTNAME")

ALLOWED_HOSTS = [
    "calturalarchivebackend.onrender.com",
    "127.0.0.1",
    "localhost",
] + env_list("EXTRA_ALLOWED_HOSTS")
if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)

# Frontend origins (CORS & CSRF require the full scheme and no trailing slash).
# More origins can be added without code changes via the FRONTEND_ORIGINS env var
# in Render (comma-separated), e.g. a custom domain later.
FRONTEND_URL = "https://culturalarchive-8cvd0n9gk-almarufdevelopers.vercel.app"
PRODUCTION_FRONTEND_URL = "https://culturalarchive.vercel.app"

CORS_ALLOWED_ORIGINS = [
    PRODUCTION_FRONTEND_URL,
    FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
] + env_list("FRONTEND_ORIGINS")

# Vercel gives every deployment its own address (culturalarchive-<id>-almarufdevelopers.vercel.app),
# so this pattern keeps the site working after each new deploy.
CORS_ALLOWED_ORIGIN_REGEXES = [
    r"^https://culturalarchive-[a-z0-9]+-almarufdevelopers\.vercel\.app$",
]

CSRF_TRUSTED_ORIGINS = [
    "https://calturalarchivebackend.onrender.com",
    PRODUCTION_FRONTEND_URL,
    FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:8000",
] + env_list("FRONTEND_ORIGINS")
if RENDER_HOST:
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_HOST}")

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600          # raise to 31536000 once you're sure HTTPS works everywhere
    SECURE_CONTENT_TYPE_NOSNIFF = True

# ──────────────────────────────────────────────
# Apps & middleware
# ──────────────────────────────────────────────
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    "corsheaders",
    "rest_framework",
    "rest_framework.authtoken",
    "storages",          # django-storages (Cloudflare R2 / S3)
    "mytestapp",
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',   # serves static files in production
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'projecttest.urls'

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

WSGI_APPLICATION = 'projecttest.wsgi.application'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ──────────────────────────────────────────────
# REST framework
# ──────────────────────────────────────────────
REST_FRAMEWORK = {
    # Token auth for staff/API clients. The public archive endpoints are read-only and open.
    "DEFAULT_AUTHENTICATION_CLASSES": [
        'rest_framework.authentication.TokenAuthentication',
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    # Pagination (drives the "Show more records" button on the frontend)
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 12,
    # Basic protection for a public API
    "DEFAULT_THROTTLE_CLASSES": ["rest_framework.throttling.AnonRateThrottle"],
    "DEFAULT_THROTTLE_RATES": {"anon": "120/min"},
}

# ──────────────────────────────────────────────
# Database
# ──────────────────────────────────────────────
# Set DATABASE_URL in Render (and in your local .env if you want to use Postgres locally).
# Without it, local development falls back to SQLite so no credentials live in code.
_database_url = os.getenv("DATABASE_URL")
if _database_url:
    DATABASES = {
        'default': dj_database_url.parse(
            _database_url,
            conn_max_age=600,
            conn_health_checks=True,
            ssl_require=not DEBUG,
        )
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# ──────────────────────────────────────────────
# Auth / i18n
# ──────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# ──────────────────────────────────────────────
# Static files
# ──────────────────────────────────────────────
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# ──────────────────────────────────────────────
# Media files (photographs + generated thumbnails)
# ──────────────────────────────────────────────
# Render's disk is EPHEMERAL: local uploads vanish on every deploy. For a photo archive
# that is unacceptable, so production uses Cloudflare R2 (S3-compatible) when the
# R2_* variables are set. Locally, files go to ./media.
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

if os.getenv("R2_BUCKET_NAME"):
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": os.getenv("R2_BUCKET_NAME"),
            "access_key": os.getenv("R2_ACCESS_KEY_ID"),
            "secret_key": os.getenv("R2_SECRET_ACCESS_KEY"),
            "endpoint_url": os.getenv("R2_ENDPOINT_URL"),      # https://<account-id>.r2.cloudflarestorage.com
            "custom_domain": os.getenv("R2_PUBLIC_DOMAIN"),    # e.g. media.yourdomain.org or pub-xxxx.r2.dev
            "region_name": "auto",
            "signature_version": "s3v4",
            "default_acl": None,
            "querystring_auth": False,
            "file_overwrite": False,
        },
    }

# Upload limits (archive photos can be large scans)
DATA_UPLOAD_MAX_MEMORY_SIZE = 20 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# ──────────────────────────────────────────────
# Email (console backend, prints emails to logs)
# ──────────────────────────────────────────────
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# ──────────────────────────────────────────────
# M-Pesa settings
# ──────────────────────────────────────────────
MPESA_ENV = os.getenv("MPESA_ENV", "sandbox")
MPESA_CONSUMER_KEY = os.getenv("MPESA_CONSUMER_KEY")
MPESA_CONSUMER_SECRET = os.getenv("MPESA_CONSUMER_SECRET")
MPESA_PASSKEY = os.getenv("MPESA_PASSKEY")
MPESA_CALLBACK_URL = os.getenv(
    "MPESA_CALLBACK_URL",
    "https://calturalarchivebackend.onrender.com/p"
)
MPESA_SHORTCODE = os.getenv("MPESA_SHORTCODE", "174379")