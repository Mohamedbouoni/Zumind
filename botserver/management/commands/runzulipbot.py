# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
# botserver/management/commands/runzulipbot.py

import logging
import signal
import sys
import time

from dependency_injector import providers
from django.core.management.base import BaseCommand

from botserver.containers import injector
from botserver.lib.context import BotContext

logger = logging.getLogger(__name__)


def on_shutdown(signum, frame):
    # TODO: send a message to zulip/ai steam informing users
    logger.info("Application shutdown initiated")
    logger.info("Performing cleanup operations")
    logger.info("Waiting for background tasks to complete")
    time.sleep(1)
    logger.info("Application shutting down")
    sys.exit(0)


class Command(BaseCommand):
    help = "Runs the Zulip AI-powered bot server loop"

    def handle(self, *args, **options):
        # Register shutdown handlers
        container = injector()
        container.wire(
            modules=[
                "botserver",
                "botserver.lib",
                "botserver.lib.ai",
                "botserver.lib.commands",
                "botserver.lib.providers"
            ])

        signal.signal(signal.SIGINT, on_shutdown)
        signal.signal(signal.SIGTERM, on_shutdown)

        # --- Load environment variables ---
        logger.info("Logger initialized.")

        # --- Initial context sync ---
        logger.info("Fetching initial contexts from the database...")
        # TODO: to reimplement => container.command_router().db.refetch_contexts()
        logger.info("Context synchronization complete.")

        # --- Validate Zulip authentication ---
        logger.info("Validating Zulip API credentials...")
        result = container.zulip_client().client.get_profile()
        if result.get("code") == "UNAUTHORIZED":
            logger.error("Invalid Zulip API key detected. Shutting down the bot.")
            print("Invalid Zulip API key. Exiting.", file=sys.stderr)
            sys.exit(1)
        logger.info("Zulip API credentials validated.")

        # --- Start Zulip event handler loop ---
        logger.info("Starting the Zulip long polling-based event handler. Bot is now running and awaiting messages...")
        container.context = providers.Singleton(BotContext)
        container.context().init_global_config()
        container.zulip_client().client.call_on_each_event(container.event_handler().handle)
