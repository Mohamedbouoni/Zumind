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

from botserver.models.constants import ConfigScope


class BotConfigManager(models.Manager):
    def get_config(self, key, scope=None):
        """
        Retrieve the config value for a specific key and context.
        Priority: context > global.
        """
        contexts = []
        if scope:
            contexts.append(scope)
        contexts.append(ConfigScope.APP.value)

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
