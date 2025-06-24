# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botserver.containers import injector
from botserver.models import BotConfig
from botserver.models.bot_config import ConfigKey, ConfigScope


class BotContext:
    def __init__(self):
        self.container = injector()

    def init_global_config(self):
        global_provider = BotConfig.objects.get_config(ConfigKey.PROVIDER, ConfigScope.APP)
        if not global_provider:
            # Load the default value from configuration files
            BotConfig.objects.set_config(key=ConfigKey.PROVIDER, raw_value=self.container.config().DEFAULT_PROVIDER,
                                         scope=ConfigScope.APP)

    def get_context_config(self, key: str, context_name: str = "global"):
        self.data = "test"
        return BotConfig.objects.get_config(key, context_name)

    def prepare_config(self):
        self.data = "test"
        return None
