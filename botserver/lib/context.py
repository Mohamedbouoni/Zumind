# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botserver.models import BotConfig
from botserver.models.bot_config import ConfigKey, ConfigScope


class BotContext:
    def __init__(self):
        from botserver.containers import injector
        self.container = injector()

    def init_global_config(self):
        """
        Initialize global config keys if they are not already set.
        Initialization is made from the default configuration.
        """
        if self.get_context_config(ConfigKey.PROVIDER, ConfigScope.APP) is None:
            self.set_context_config(
                key=ConfigKey.PROVIDER,
                raw_value=self.container.config().DEFAULT_PROVIDER,
                scope=ConfigScope.APP
            )

        if self.get_context_config(ConfigKey.MODEL, ConfigScope.APP) is None:
            self.set_context_config(
                key=ConfigKey.MODEL,
                raw_value=self.container.config().DEFAULT_MODEL,
                scope=ConfigScope.APP
            )

        if self.get_context_config(ConfigKey.PROMPT, ConfigScope.APP) is None:
            self.set_context_config(
                key=ConfigKey.PROMPT,
                raw_value=self.container.config().BOT_PROMPT,
                scope=ConfigScope.APP
            )

        if self.get_context_config(ConfigKey.TEMPERATURE, ConfigScope.APP) is None:
            self.set_context_config(
                key=ConfigKey.TEMPERATURE,
                raw_value=self.container.config().AI_TEMPERATURE,
                scope=ConfigScope.APP
            )

        if self.get_context_config(ConfigKey.MAX_TOKENS, ConfigScope.APP) is None:
            self.set_context_config(
                key=ConfigKey.MAX_TOKENS,
                raw_value=self.container.config().AI_MAX_TOKENS,
                scope=ConfigScope.APP
            )

    def get_context_config(self, key: str, scope: str = ConfigScope.APP):
        """
        Retrieve a config value for a specific key and context.
        """
        return BotConfig.objects.get_config(key, scope) or BotConfig.objects.get_config(key)

    def set_context_config(self, key: str, raw_value, scope: str = ConfigScope.APP):
        """
        Set a config value for a specific key and context.
        """
        return BotConfig.objects.set_config(key=key, raw_value=raw_value, scope=scope)

    def remove_context_config(self, key: str, scope: str = ConfigScope.TOPIC):
        """
        Remove a config value for a specific key and context.
        """
        return BotConfig.objects.remove_config(key=key, scope=scope)
