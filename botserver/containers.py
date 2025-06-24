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

from dependency_injector import containers, providers

from botserver.lib.bot_ai import BotAI
from botserver.lib.command_router import CommandRouter
from botserver.lib.config import BotConfig
from botserver.lib.event_handler import ZulipEventHandler
from botserver.lib.registry import AIBackendRegistry
from botserver.lib.zulip_client import ZulipBotClient

logger = logging.getLogger(__name__)


class Container(containers.DeclarativeContainer):
    # config = providers.Configuration()

    # --- Initialize Zulip client ---
    logger.info("Initializing Zulip client...")
    zulip_client = providers.Singleton(ZulipBotClient)
    logger.info(f"Zulip client initialized. Bot email: {zulip_client().client.email}")

    # --- Load config from env and Zulip client ---
    logger.info("Loading bot configuration...")
    config = providers.Singleton(BotConfig, zulip_client=zulip_client())
    logger.info(f"Configuration loaded: BOT_NAME={config().BOT_NAME}, VERSION={config().VERSION}")

    # --- Initialize core services ---
    logger.info("Initializing AI backend...")
    bot_ai = providers.Singleton(BotAI,
                                 default_model_name=config().DEFAULT_MODEL,
                                 bot_prompt=config().BOT_PROMPT)
    logger.info("AI backend initialized.")

    logger.info("Initializing command router...")
    command_router = providers.Singleton(CommandRouter,
                                         zulip_client=zulip_client(),
                                         bot_name=config().BOT_NAME,
                                         permissions_set_context=config().PERMISSIONS_SET_CONTEXT,
                                         contexts={},
                                         whitelist_set=config().whitelisted_users_set,
                                         ai=bot_ai)
    logger.info("Command router initialized.")

    logger.info("Initializing event handler...")
    event_handler = providers.Singleton(ZulipEventHandler,
                                        zulip_client=zulip_client(),
                                        bot_ai=bot_ai,
                                        contexts={},
                                        bot_name=config().BOT_NAME,
                                        version=config().VERSION,
                                        permissions_set_context=config().PERMISSIONS_SET_CONTEXT,
                                        whitelist_set=config().whitelisted_users_set,
                                        command_router=command_router)
    logger.info("Event handler initialized.")

    logger.info("Initializing AI providers backend...")
    registry = providers.Singleton(AIBackendRegistry)
    logger.info("AI providers backend initialized.")


_container_instance = None


def injector():
    global _container_instance
    if _container_instance is None:
        _container_instance = Container()
    return _container_instance
