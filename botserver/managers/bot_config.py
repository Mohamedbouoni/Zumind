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

from botserver.models.constants import ConfigKey, ConfigScope


class BotConfigManager(models.Manager):
    def get_config(self, key, scope=None):
        """
        Retrieve the config value for a specific key and context.
        Priority: context > global.
        For ConfigKey.PROMPT, concatenate unique values from both session and app scopes.
        """
        contexts = []
        if scope:
            contexts.append(scope)
        contexts.append(ConfigScope.APP.value)

        if key == ConfigKey.PROMPT.value:
            prompt_values = []
            seen_prompts = set()
            for ctx in contexts:
                cfg = self.filter(key=key, scope=ctx).order_by('-updated_at').first()
                if cfg:
                    val = cfg.value
                    value = val.get("value") if isinstance(val, dict) and "value" in val else val
                    if value and value not in seen_prompts:
                        prompt_values.append(value)
                        seen_prompts.add(value)
            return '\n'.join(prompt_values[::-1]) if prompt_values else None
        else:
            for ctx in contexts:
                cfg = self.filter(key=key, scope=ctx).order_by('-updated_at').first()
                if cfg:
                    val = cfg.value
                    return val.get("value") if isinstance(val, dict) and "value" in val else val
        return None

    def set_config(self, key, raw_value, scope=ConfigScope.APP.value):
        """
        Store a config value, wrapping it as JSON {"value": raw_value}.
        Updates existing config or creates a new one.
        """
        wrapped_value = {"value": raw_value}

        obj, created = self.update_or_create(
            key=key,
            scope=scope,
            defaults={"value": wrapped_value}
        )
        return obj

    def remove_config(self, key, scope=ConfigScope.TOPIC):
        """
        Remove a config value for a specific key and context.
        """
        from botserver.models import BotConfig
        try:
            config = self.get(key=key, scope=scope)
            config.delete()
            return True
        except BotConfig.DoesNotExist:
            return False

    def remove_config_group(self, scope=ConfigScope.TOPIC):
        """
        Remove all config values for a specific scope.
        """
        from botserver.models import BotConfig
        try:
            # Get all configurations for the given scope
            configs = self.filter(scope=scope)
            # Delete all matching configurations
            configs.delete()
            return True
        except Exception as e:
            self.model.objects.none().delete()  # Safe delete
            return False
