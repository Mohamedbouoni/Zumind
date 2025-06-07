import os
import sys
from dotenv import load_dotenv
from utils.logging import BotLogger
from utils.db import BotDB
from utils.ai import BotAI
from utils.zulip_client import ZulipBotClient
from utils.session import SessionManager
from utils.command_router import CommandRouter
from utils.event_handler import ZulipEventHandler
from utils.config import BotConfig

def main():
    load_dotenv()
    BotLogger(log_file="zulip_ovhai_bot.log", env_var="LOGLEVEL", default_level="DEBUG")
    db = BotDB()
    zulip_client = ZulipBotClient()
    config = BotConfig(zulip_client.client)
    bot_ai = BotAI(db=db, model_name=config.MODEL_NAME, api_key=config.API_KEY, model_url=config.MODEL_URL, bot_prompt=config.BOT_PROMPT)
    session_manager = SessionManager()
    command_router = CommandRouter(
        db=db,
        zulip_client=zulip_client,
        bot_name=config.BOT_NAME,
        permissions_set_context=config.PERMISSIONS_SET_CONTEXT,
        contexts={},
        whitelist_set=config.whitelisted_users_set,
    )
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
    db.refetch_contexts()
    result = zulip_client.client.get_profile()
    if result.get("code") == "UNAUTHORIZED":
        sys.exit(1)
    zulip_client.client.call_on_each_event(event_handler.handle)

if __name__ == "__main__":
    main()
