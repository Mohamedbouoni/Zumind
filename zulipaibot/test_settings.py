# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from .settings import *
import environ

env = environ.Env()

DEBUG = False

# Test database configuration
DATABASES = {
    'default': {
        'ENGINE'  : 'django.db.backends.postgresql_psycopg2',
        'NAME'    : 'zulipaibot_test',
        'USER'    : 'zulipaibot_test',
        'PASSWORD': 'zulipaibot_test',
        'HOST'    : env('DB_HOST', default='localhost'),
        'PORT'    : env('DB_PORT', default=5432),
        'TEST'    : {
            'NAME': 'zulipaibot_test',  # Django will create this automatically
        }
    }
}


# Alternative: Use SQLite for faster testing (recommended for unit tests)
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.sqlite3',
#         'NAME': ':memory:',
#     }
# }

# disable migrations for faster testing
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
    'version'                 : 1,
    'disable_existing_loggers': False,
    'handlers'                : {
        'null': {
            'class': 'logging.NullHandler',
        },
    },
    'loggers'                 : {
        'django'   : {
            'handlers': ['null'],
            'level'   : 'INFO',
        },
        'botserver': {
            'handlers': ['null'],
            'level'   : 'INFO',
        },
    },
}

BOT_NAME = env('BOT_NAME', default='TestBot')

# Celery settings for testing
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# AI configuration for testing
AI_TEMPERATURE = 0.7
AI_MAX_TOKENS = 1000
AI_MAX_RETRIES = 3
OPEN_AI_DEFAULT_MODEL = 'gpt-4o-mini'
OVH_AI_DEFAULT_MODEL = 'test-model'

PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Use locmem email backend for testing
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
