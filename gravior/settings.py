"""
Configuración de Django (5.2 LTS) para el sitio corporativo GRAVIOR.

Los valores sensibles o dependientes del entorno se leen desde el archivo
.env (ver .env.example).

https://docs.djangoproject.com/en/5.2/topics/settings/
https://docs.djangoproject.com/en/5.2/ref/settings/
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')


def env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ('1', 'true', 'yes', 'on')


def env_list(name, default=''):
    return [item.strip() for item in os.getenv(name, default).split(',') if item.strip()]


# Seguridad
# https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    raise ImproperlyConfigured('Falta SECRET_KEY en el archivo .env (ver .env.example).')

DEBUG = env_bool('DEBUG', default=False)

ALLOWED_HOSTS = env_list(
    'ALLOWED_HOSTS',
    '127.0.0.1,localhost,192.168.1.10'
)

CSRF_TRUSTED_ORIGINS = env_list('CSRF_TRUSTED_ORIGINS')

# GRAVIOR | Permitir identificación del sitio en reproductores de YouTube
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# Aplicaciones

INSTALLED_APPS = [
    'apps.core.admin_site.GraviorAdminConfig',  # admin con grupos ordenados (apps/core/admin_site.py)
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Apps del proyecto (una por dominio de contenido)
    'apps.core.apps.CoreConfig',
    'apps.inicio',
    'apps.empresa',
    'apps.genetica',
    'apps.calidad',
    'apps.productos',
    'apps.infraestructura',
    'apps.equipo',
    'apps.aliados',
    'apps.actualidad',
    'apps.contacto',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'gravior.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.site',
                'apps.core.seo.seo_context_processor',
            ],
        },
    },
]

WSGI_APPLICATION = 'gravior.wsgi.application'


# Base de datos
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

# SQLite en desarrollo local; PostgreSQL 16 en Docker, como RedPlus.
# Docker Compose utiliza las mismas variables POSTGRES_* para el servicio postgres.
DB_ENGINE = os.getenv('DB_ENGINE', 'sqlite').strip().lower()

if DB_ENGINE in ('sqlite', 'sqlite3'):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
elif DB_ENGINE in ('postgres', 'postgresql'):
    required_db_variables = ('POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD')
    missing_db_variables = [name for name in required_db_variables if not os.getenv(name)]
    if missing_db_variables:
        raise ImproperlyConfigured(
            'Faltan variables PostgreSQL en .env: ' + ', '.join(missing_db_variables)
        )
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ['POSTGRES_DB'],
            'USER': os.environ['POSTGRES_USER'],
            'PASSWORD': os.environ['POSTGRES_PASSWORD'],
            'HOST': os.getenv('POSTGRES_HOST', 'postgres'),
            'PORT': os.getenv('POSTGRES_PORT', '5432'),
        }
    }
else:
    raise ImproperlyConfigured(
        'DB_ENGINE debe ser sqlite o postgresql; valor recibido: ' + repr(DB_ENGINE)
    )

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Validación de contraseñas
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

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


# Idioma y zona horaria
# Sitio solo en español. USE_I18N se mantiene activo para que el admin y los
# mensajes de Django se muestren en español; no se usan i18n_patterns.

LANGUAGE_CODE = 'es'

LANGUAGES = [
    ('es', 'Español'),
]

TIME_ZONE = 'America/Guayaquil'

USE_I18N = True

USE_TZ = True


# Archivos estáticos (assets de Crafto en static/)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'






# HTTPS se valida en el servidor. En desarrollo DEBUG=True no se fuerza SSL.
SECURE_SSL_REDIRECT = env_bool('SECURE_SSL_REDIRECT', default=not DEBUG)
SESSION_COOKIE_SECURE = env_bool('SESSION_COOKIE_SECURE', default=not DEBUG)
CSRF_COOKIE_SECURE = env_bool('CSRF_COOKIE_SECURE', default=not DEBUG)
# HSTS solo después de confirmar HTTPS y todas las rutas; aumentar progresivamente.
SECURE_HSTS_SECONDS = int(os.getenv('SECURE_HSTS_SECONDS', '0'))
# Habilitar únicamente detrás de un proxy propio que establezca y sanee X-Forwarded-Proto.
if env_bool('TRUST_PROXY_SSL_HEADER', default=False):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')


# Formulario de contacto: máximo de envíos por IP en la ventana (segundos).
# Usa la caché de Django; en producción conviene una caché compartida
# (por ejemplo FileBasedCache o DatabaseCache) para que el límite sea común
# a todos los procesos.
CONTACT_RATE_LIMIT = int(os.getenv('CONTACT_RATE_LIMIT', '5'))
CONTACT_RATE_WINDOW = int(os.getenv('CONTACT_RATE_WINDOW', '3600'))

# Dominio público canónico para enlaces SEO y tarjetas sociales (sin barra final).
# Ej.: SEO_SITE_URL=https://www.dominio.com; si está vacío usa el host de la petición.
SEO_SITE_URL = os.getenv('SEO_SITE_URL', '').strip().rstrip('/')

# Permite servir MEDIA mediante Django cuando se habilite expresamente.
# Solución temporal; para tráfico elevado se recomienda servir MEDIA con Nginx.
SERVE_MEDIA_WITH_DJANGO = env_bool('SERVE_MEDIA_WITH_DJANGO', default=False)

# GRAVIOR - CONFIGURACION SMTP MXROUTE
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', 'fusion.mxrouting.net')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '465'))
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = env_bool('EMAIL_USE_TLS', default=False)
EMAIL_USE_SSL = env_bool('EMAIL_USE_SSL', default=True)
EMAIL_TIMEOUT = int(os.getenv('EMAIL_TIMEOUT', '20'))
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER)
SERVER_EMAIL = os.getenv('SERVER_EMAIL', DEFAULT_FROM_EMAIL)
CONTACT_RECIPIENT_EMAIL = os.getenv('CONTACT_RECIPIENT_EMAIL', 'info@gravior.ec')
if EMAIL_USE_TLS and EMAIL_USE_SSL:
    raise ImproperlyConfigured('EMAIL_USE_TLS y EMAIL_USE_SSL no pueden estar activos simultáneamente.')


# ==================================================
# GRAVIOR | REGISTRO DE ERRORES EN PRODUCCIÓN
# Permite visualizar errores HTTP 500 en Docker.
# ==================================================

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,

    "handlers": {
        "console_errors": {
            "level": "ERROR",
            "class": "logging.StreamHandler",
        },
    },

    "loggers": {
        "django.request": {
            "handlers": ["console_errors"],
            "level": "ERROR",
            "propagate": True,
        },
    },
}
