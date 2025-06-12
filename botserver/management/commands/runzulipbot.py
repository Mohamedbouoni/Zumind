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

from django.core.management.base import BaseCommand

from dotenv import load_dotenv

from botserver.lib.bot_ai import BotAI
from botserver.lib.command_router import CommandRouter
from botserver.lib.config import BotConfig
from botserver.lib.db import BotDB
from botserver.lib.event_handler import ZulipEventHandler
from botserver.lib.session import SessionManager
from botserver.lib.zulip_client import ZulipBotClient

logger = logging.getLogger(__name__)

def on_shutdown(signum, frame):
    logger.info("Application shutdown initiated")
    logger.info("Performing cleanup operations")
    logger.info("Waiting for background tasks to complete")
    time.sleep(2)
    logger.info("Application shutting down")
    sys.exit(0)

class Command(BaseCommand):
    help = "Runs the Zulip AI-powered bot server loop"

    def handle(self, *args, **options):
        # Register shutdown handlers
        signal.signal(signal.SIGINT, on_shutdown)
        signal.signal(signal.SIGTERM, on_shutdown)

        # --- Load environment variables ---
        load_dotenv()
        logger.info("Logger initialized.")

        # --- Initialize Database ---
        logger.info("Initializing database...")
        db = BotDB()
        logger.info("Database initialized successfully.")

        # --- Initialize Zulip client ---
        logger.info("Initializing Zulip client...")
        zulip_client = ZulipBotClient()
        logger.info(f"Zulip client initialized. Bot email: {zulip_client.client.email}")

        # --- Load config from env and Zulip client ---
        logger.info("Loading bot configuration...")
        config = BotConfig(zulip_client.client)
        logger.info(f"Configuration loaded: BOT_NAME={config.BOT_NAME}, VERSION={config.VERSION}")

        # --- Initialize core services ---
        logger.info("Initializing AI backend...")
        bot_ai = BotAI(
            db=db,
            default_model_name=config.MODEL_NAME,
            default_api_key=config.API_KEY,
            bot_prompt=config.BOT_PROMPT
        )
        logger.info("AI backend initialized.")

        logger.info("Initializing session manager...")
        session_manager = SessionManager()
        logger.info("Session manager ready.")

        logger.info("Initializing command router...")
        command_router = CommandRouter(
            db=db,
            zulip_client=zulip_client,
            bot_name=config.BOT_NAME,
            permissions_set_context=config.PERMISSIONS_SET_CONTEXT,
            contexts={},
            whitelist_set=config.whitelisted_users_set,
            ai=bot_ai
        )
        logger.info("Command router initialized.")

        logger.info("Initializing event handler...")
        event_handler = ZulipEventHandler(
            zulip_client=zulip_client,
            bot_ai=bot_ai,
            db=db,
            session_manager=session_manager,
            contexts={},
            bot_name=config.BOT_NAME,
            version=config.VERSION,
            permissions_set_context=config.PERMISSIONS_SET_CONTEXT,
            whitelist_set=config.whitelisted_users_set,
            command_router=command_router,
        )
        logger.info("Event handler initialized.")

        # --- Initial context sync ---
        logger.info("Fetching initial contexts from the database...")
        db.refetch_contexts()
        logger.info("Context synchronization complete.")

        # --- Validate Zulip authentication ---
        logger.info("Validating Zulip API credentials...")
        result = zulip_client.client.get_profile()
        if result.get("code") == "UNAUTHORIZED":
            logger.error("Invalid Zulip API key detected. Shutting down the bot.")
            print("Invalid Zulip API key. Exiting.", file=sys.stderr)
            sys.exit(1)
        logger.info("Zulip API credentials validated.")

        # --- Start Zulip event handler loop ---
        logger.info("Starting the Zulip event handler loop. Bot is now running and awaiting messages...")
        zulip_client.client.call_on_each_event(event_handler.handle)
