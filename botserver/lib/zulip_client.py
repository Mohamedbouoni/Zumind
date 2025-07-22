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
import os
import re
import tempfile
from typing import Any, Dict
from urllib.parse import urlparse

import pycurl
import requests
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

    def download_zulip_file(self, file_path: str) -> str:
        """Download a file from Zulip using pycurl and save it with its original filename."""
        try:
            # Extract the filename from the URL
            parsed_url = urlparse(file_path)
            file_name = os.path.basename(parsed_url.path)
            temp_dir = tempfile.mkdtemp()
            temp_file = os.path.join(temp_dir, file_name)

            # First, get the temporary URL for the file
            api_endpoint = f"{self.client.base_url}v1{file_path}"

            # Make the authenticated request to get the download URL
            response = requests.get(api_endpoint, auth=(self.client.email, self.client.api_key))
            if response.status_code != 200:
                self.logger.error(f"Failed to get download URL. Status code: {response.status_code}")
                return ""

            data = response.json()
            if data.get("result") != "success":
                self.logger.error(f"API request failed: {data.get('msg', 'Unknown error')}")
                return ""

            file_url = f"{self.client.base_url.removesuffix('/api/')}{data.get('url')}"

            # Download the file using pycurl
            with open(temp_file, 'wb') as f:
                c = pycurl.Curl()
                c.setopt(pycurl.URL, file_url)
                c.setopt(pycurl.USERNAME, self.client.email)
                c.setopt(pycurl.PASSWORD, self.client.api_key)
                c.setopt(pycurl.WRITEDATA, f)
                c.perform()
                c.close()

            self.logger.info(f"File downloaded successfully to {temp_file}")
            return temp_file

        except Exception as e:
            self.logger.error(f"Error during file download: {str(e)}")
            return ""

    def extract_files_from_message(self, message_content: str) -> list:
        """Extracts and deduplicates file URLs from a Zulip message."""
        try:
            # Regex pattern to match Markdown file links
            file_pattern = r'\[.*?\]\((/user_uploads/.*?)\)'
            matches = re.findall(file_pattern, message_content)

            if not matches:
                self.logger.info("No files found in the message.")
                return []

            # Deduplicate files while preserving order
            seen = set()
            unique_files = []
            for file in matches:
                if file not in seen:
                    seen.add(file)
                    unique_files.append(file)

            self.logger.info(f"Found {len(unique_files)} unique files.")
            return unique_files

        except Exception as e:
            self.logger.error(f"Error extracting files: {str(e)}")
            return []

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
