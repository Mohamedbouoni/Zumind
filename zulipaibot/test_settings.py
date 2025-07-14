

from .settings import *

DEBUG = False

# Test database configuration
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': env('DB_NAME', default='zulipaibot'),
        'USER': env('DB_USER', default='zulipai_user'),
        'PASSWORD': env('DB_PASS'),
        'HOST': env('DB_HOST', default='localhost'),
        'PORT': env('DB_PORT', default=5432),
        'TEST': {
            'NAME': 'test_zulipaibot_auto',  # Django will create this automatically
        }
    }
}


# Disable migrations for faster testing (optional)
class DisableMigrations:
    def __contains__(self, item):
        return True

    def __getitem__(self, item):
        return None


# Uncomment this line if you want to disable migrations during testing
# MIGRATION_MODULES = DisableMigrations()

# Use in-memory cache for testing
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}

# Disable logging during tests (optional)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'null': {
            'class': 'logging.NullHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['null'],
            'level': 'INFO',
        },
        'botserver': {
            'handlers': ['null'],
            'level': 'INFO',
        },
    },
}

# Test-specific bot configuration
BOT_NAME = env('BOT_NAME')


CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True


AI_TEMPERATURE = 0.7
AI_MAX_TOKENS = 1000
AI_MAX_RETRIES = 3
OPEN_AI_DEFAULT_MODEL = 'gpt-4o-mini'
OVH_AI_DEFAULT_MODEL = 'test-model'


PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]


EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'