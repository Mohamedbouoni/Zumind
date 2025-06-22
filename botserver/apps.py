# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.apps import AppConfig
from django.db.models.signals import post_init
from django.dispatch import receiver

from botserver import container


class BotServerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'botserver'

    def ready(self):
        # Initialize your DI container here
        container.wire(
            modules=[
                "botserver",
                "botserver.lib",
                "botserver.lib.ai",
                "botserver.lib.commands",
                "botserver.lib.providers"
            ])

        @receiver(post_init)
        def on_post_migrate(sender, **kwargs):
            from botserver.lib.context import BotContext
            from dependency_injector import providers
            container.bot_context = providers.Singleton(BotContext)
            # FIXME : load application settings and setup if needed
            container.bot_context().get_context_config("provider")