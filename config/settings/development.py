from .base import *

# Debug settings
DEBUG = True

# Allowed hosts for development
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# Database for development
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Email backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Debug toolbar (temporarily disabled)
# INSTALLED_APPS += [
#     'debug_toolbar',
# ]

# MIDDLEWARE += [
#     'debug_toolbar.middleware.DebugToolbarMiddleware',
# ]

# INTERNAL_IPS = [
#     '127.0.0.1',
# ]

# Debug toolbar configuration
# DEBUG_TOOLBAR_CONFIG = {
#     'SHOW_COLLAPSED': True,
#     'SHOW_TEMPLATE_CONTEXT': True,
# }

# Django extensions (temporarily disabled)
# INSTALLED_APPS += [
#     'django_extensions',
# ]
