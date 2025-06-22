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

from botserver.models.context import ContextScope


class BotConfigManager(models.Manager):
    def get_config(self, key, context=None):
        """
        Retrieve the config value for a specific key and context.
        Priority: context > global.
        """
        contexts = []
        if context:
            contexts.append(context)
        contexts.append(ContextScope.APP.value)
        for ctx in contexts:
            cfg = self.filter(key=key, context=ctx).order_by('-updated_at').first()
            if cfg:
                return cfg.value
        return None
