# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.db import models


class ConfigKey(models.TextChoices):
    PROVIDER = 'provider', 'PROVIDER'
    MODEL = 'model', 'MODEL'
    PROMPT = 'prompt', 'PROMPT'
    TEMPERATURE = 'temperature', 'TEMPERATURE'
    MAX_TOKENS = 'max_tokens', 'MAX_TOKENS'
    MAX_RETRIES = 'max_retries', 'MAX_RETRIES'
    # Add more config keys as needed


class ConfigScope(models.TextChoices):
    """Enum for different config scopes"""
    APP = 'app', 'APP'
    USER = 'user', 'USER'
    TOPIC = 'topic', 'TOPIC'
    # Add more scopes as needed


class MessageType(models.TextChoices):
    """Enum for different message types"""
    COMMAND = 'command', 'COMMAND'  # A command executed by the user
    HELP = 'help', 'HELP'  # Help reply shared by the AI bot
    ERROR = 'error', 'ERROR'  # Error shared by the AI bot
    DEBUG = 'debug', 'DEBUG'  # A debug message by the bot
