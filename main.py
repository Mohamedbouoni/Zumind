# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import logging
import signal
import sys
import time

from dotenv import load_dotenv

from server.bot_ai import BotAI
from server.command_router import CommandRouter
from server.config import BotConfig
from server.db import BotDB
from server.event_handler import ZulipEventHandler
from server.logging import BotLogger
from server.session import SessionManager
from server.zulip_client import ZulipBotClient


def main():
    """
    Main entry point for the Zulip AI-powered bot.
    Initializes all dependencies, loads configuration, and starts the Zulip event loop.
    """

    # --- Load environment variables ---
    load_dotenv()
    logging.info("Environment variables loaded from .env file.")

    # --- Logging setup ---
    BotLogger(
        log_file="zulip_ovhai_bot.log",
        env_var="LOGLEVEL",
        default_level="DEBUG"
    )
    logging.info("Logger initialized.")

    # --- Initialize Database ---
    logging.info("Initializing database...")
    db = BotDB()
    logging.info("Database initialized successfully.")

    # --- Initialize Zulip client ---
    logging.info("Initializing Zulip client...")
    zulip_client = ZulipBotClient()
    logging.info(f"Zulip client initialized. Bot email: {zulip_client.client.email}")

    # --- Load config from env and Zulip client ---
    logging.info("Loading bot configuration...")
    config = BotConfig(zulip_client.client)
    logging.info(f"Configuration loaded: BOT_NAME={config.BOT_NAME}, VERSION={config.VERSION}")

    # --- Initialize core services ---
    logging.info("Initializing AI backend...")
    bot_ai = BotAI(
        db=db,
        default_model_name=config.MODEL_NAME,
        default_api_key=config.API_KEY,
        # model_url=config.MODEL_URL,
        bot_prompt=config.BOT_PROMPT
    )
    logging.info("AI backend initialized.")

    logging.info("Initializing session manager...")
    session_manager = SessionManager()
    logging.info("Session manager ready.")

    logging.info("Initializing command router...")
    command_router = CommandRouter(
        db=db,
        zulip_client=zulip_client,
        bot_name=config.BOT_NAME,
        permissions_set_context=config.PERMISSIONS_SET_CONTEXT,
        contexts={},
        whitelist_set=config.whitelisted_users_set,
        ai=bot_ai
    )
    logging.info("Command router initialized.")

    logging.info("Initializing event handler...")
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
    logging.info("Event handler initialized.")

    # --- Initial context sync ---
    logging.info("Fetching initial contexts from the database...")
    db.refetch_contexts()
    logging.info("Context synchronization complete.")

    # --- Validate Zulip authentication ---
    logging.info("Validating Zulip API credentials...")
    result = zulip_client.client.get_profile()
    if result.get("code") == "UNAUTHORIZED":
        logging.error("Invalid Zulip API key detected. Shutting down the bot.")
        print("Invalid Zulip API key. Exiting.", file=sys.stderr)
        sys.exit(1)
    logging.info("Zulip API credentials validated.")

    # --- Start Zulip event handler loop ---
    logging.info("Starting the Zulip event handler loop. Bot is now running and awaiting messages...")
    zulip_client.client.call_on_each_event(event_handler.handle)


def on_shutdown(signum, frame):
    """Handle application shutdown gracefully."""
    logging.info("Application shutdown initiated")

    # Your cleanup code here:
    # - Close database connections
    # - Release resources
    # - Save state if needed
    logging.info("Performing cleanup operations")

    # Wait for any background tasks to complete
    logging.info("Waiting for background tasks to complete")
    time.sleep(2)  # Adjust based on your needs

    logging.info("Application shutting down")
    sys.exit(0)


# Register the shutdown handler
signal.signal(signal.SIGINT, on_shutdown)  # For Ctrl+C
signal.signal(signal.SIGTERM, on_shutdown)  # For termination signals


# Optional: Register atexit handler
def on_exit():
    logging.info("Application exited normally")


if __name__ == "__main__":
    main()
