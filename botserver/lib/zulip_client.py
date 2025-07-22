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
from typing import Any, Dict

import zulip
from langchain_community.chat_message_histories import SQLChatMessageHistory

from botserver.lib.session_ai import SessionAI
from botserver.models import BotConfig
from botserver.utils.database import DatabaseUtils


class ZulipBotClient:
    """
    Encapsulates all Zulip API interactions for this bot instance.
    """

    def __init__(self, config_file: str = ".zuliprc"):
        # TODO: handle UnrecoverableNetworkError
        self.logger = logging.getLogger(__name__)
        self.client = zulip.Client(config_file=config_file)
        self.email = self.client.email
        self.logger.info(f"Initialized ZulipBotClient with email '{self.email}'")

    def send_reply(self, reply: str, session_ai: SessionAI) -> int | None:
        """
        Send a reply to a Zulip message. Handles both private and stream messages.
        """

        message = session_ai.msg

        try:
            response = None
            msg_type = message.get("type")
            self.logger.info(
                f"Preparing to send reply. Message type: {msg_type}, To: {message.get('display_recipient')}")

            if msg_type == "private":
                recipient_emails = [r["email"] for r in message["display_recipient"]]
                response = {
                    "type"   : "private",
                    "to"     : recipient_emails,
                    "content": reply,
                }
                self.logger.info(f"Replying in private to {recipient_emails}")
            elif msg_type == "stream":
                response = {
                    "type"   : "stream",
                    "to"     : message["display_recipient"],
                    "topic"  : message["subject"],
                    "content": reply,
                }
                self.logger.info(
                    f"Replying in stream '{message['display_recipient']}', topic '{message['subject']}'"
                )
            else:
                self.logger.error(f"Unknown message type: {msg_type}")
                # TODO: raise an exception

            self.logger.debug(
                f"Reply content (truncated if long): {(reply[:60] + "...") if len(reply) > 100 else reply}")

            self.bot_typing(message, False)

            result = self.client.send_message(response)

            if result.get("result") != "success":
                self.logger.error(f"Failed to send message. Response: {result}")
                return 0
            else:
                self.logger.info(f"Message sent successfully. Zulip API response: {result}")
                return result.get("id")
        except KeyError as e:
            self.logger.error(f"Missing key in message for send_reply: {e}")
        except Exception as exc:
            self.logger.error("Exception while sending Zulip message reply.")
            self.logger.exception(exc)

    def send_direct_notification(self, user_id: int, message: str) -> int | None:
        """
        Send a direct private message notification to a specific user.
        This is used for authorization failures .
        """
        try:
            response = {
                "type"   : "private",
                "to"     : [user_id],
                "content": message,
            }

            self.logger.info(f"Sending direct notification to {user_id}")
            self.logger.debug(f"Notification msg : {message}")

            result = self.client.send_message(response)

            if result.get("result") != "success":
                self.logger.error(f"Failed to send direct notification. Response: {result}")
                return 0
            else:
                self.logger.info(f"Direct notification sent successfully. Zulip API response: {result}")
                return result.get("id")

        except Exception as exc:
            self.logger.error(f"Exception while sending direct notification to {user_id}")
            self.logger.exception(exc)
            return None

    def send_file(self, binary):
        return self.client.upload_file(binary)

    def bot_typing(self, msg: dict, is_typing: bool) -> dict:
        """
        Send typing notification to appropriate recipients
        Args:
            msg: Zulip message event dictionary
            is_typing: Boolean indicating typing start/stop
        Returns:
            dict: API response from Zulip
        """
        # Initialize base request
        request = {
            "op": "start" if is_typing else "stop"
        }

        # Handle stream messages
        if msg["type"] == "stream":
            request.update({
                "type"     : "stream",
                "stream_id": msg["stream_id"],
                "topic"    : msg["subject"]
            })
        # Handle private messages
        else:
            # Get recipient IDs (excluding our own bot)
            recipient_ids = [
                user["id"] for user in msg["display_recipient"]
                if user["email"] != self.client.email
            ]
            request["to"] = recipient_ids
        return self.client.set_typing_status(request)

    def handle_message_delete(self, event):
        if event.get("message_type") == "stream":
            topics = self.client.get_stream_topics(event.get("stream_id")).get("topics")
            for topic in topics:
                if topic.get("name") == event.get("topic"):
                    logging.info(f"Topic {event.get("topic")} found. Not deleting")
                    return

            logging.info(f"Topic {event.get("topic")} was deleted.")
            streams = self.client.get_streams().get("streams")
            for stream in streams:
                if stream.get("stream_id") == event.get("stream_id"):
                    session_id = f"<stream>{stream.get("name")}</stream>::<topic>{event.get("topic")}</topic>"
                    BotConfig.objects.remove_config_group(session_id)
                    session_history = SQLChatMessageHistory(
                        session_id=session_id,
                        connection=DatabaseUtils.get_sqlalchemy_connection_string()
                    )
                    session_history.clear()
                    return
        return

    def ge_user_by_email(self, user_email: int):
        return self.client.get

    def get_user_by_id(self, user_id: int) -> Dict[str, Any]:
        self.logger.info(f"Fetching Zulip user by ID: {user_id}")
        return self.client.get_user_by_id(user_id)

    def call_on_each_event(self, handler):
        self.logger.info("Entering Zulip event loop with handler.")
        self.client.call_on_each_event(handler)
