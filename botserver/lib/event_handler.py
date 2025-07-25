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
import re

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils.translation import gettext as _

from botserver.lib.command_router import CommandRouter
from botserver.lib.ruleset import Ruleset
from botserver.lib.session_ai import SessionAI
from botserver.lib.zulip_client import ZulipBotClient
from botserver.models import AIUsageMetadata, Whitelist


class ZulipEventHandler:
    """
    Handles all incoming Zulip events (messages) and dispatches them
    to the appropriate command or bot logic.
    """

    def __init__(
            self,
            zulip_client: ZulipBotClient,
            bot_name: str,
            version: str,
            permissions_set_context,
            command_router: CommandRouter,
    ):
        self.logger = logging.getLogger(__name__)
        self.zulip_client = zulip_client
        self.bot_name = bot_name
        self.version = version
        self.permissions_set_context = permissions_set_context
        self.command_router = command_router

        self.logger.info(
            f"Initialized with bot: {bot_name}, version: {version}"
        )

    def is_user_whitelisted(self, zulip_user_id: str) -> bool:
        whitelisted = Whitelist.objects.is_whitelisted(zulip_user_id)
        self.logger.debug(f"is_user_whitelisted({zulip_user_id}): {whitelisted}")
        return whitelisted

    def _clean_mentions(self, content: str) -> str:
        """
        Clean bot mentions from content for processing.
        Removes both plain @BotName and Zulip-style @**BotName** mentions.
        """
        # Remove Zulip-style mentions @**BotName**
        content = re.sub(r"@\*\*{bot}\*\*".format(bot=re.escape(self.bot_name)), "", content, flags=re.IGNORECASE)

        # Remove plain mentions @BotName
        content = re.sub(r"@{bot}".format(bot=re.escape(self.bot_name)), "", content, flags=re.IGNORECASE)

        return content.strip()

    def handle(self, event: dict):
        """
        Main entrypoint for event handling.
        Routes messages to commands or AI as appropriate.
        """
        if event.get("type") not in ["message", "update_message", "delete_message", "stream"]:
            self.logger.debug(f"Ignored non-message event: {event.get('type')}")
            return

        self.logger.debug(f"Received event: {event}")

        if event.get("type") == "delete_message":
            self.zulip_client.handle_message_delete(event)
            return

        if event.get("type") == "stream" and event.get("op") == "delete":
            stream_id = event.get("stream_ids")[0]
            return
        # TODO #67 if "update_message" check if the message not processed or being processed
        # check orig_content and content
        # then get the new message and process
        msg = event.get("message")
        if not msg:
            self.logger.warning("No message found in event.")
            return

        content = msg.get("content", "").strip()
        sender_email = msg.get("sender_email")
        sender_id = msg.get("sender_id")
        self.logger.info(f"Handling message from {sender_id}: {content!r}")

        # Ignore standard zulip commands
        if re.match(r'^(/me|/todo|/poll)', content):
            self.logger.debug("Ignoring zulip standard command message.")
            return

        if re.match(r'^✔', msg.get("subject")):
            self.logger.debug("Ignoring zulip standard command message.")
            return

        # Ignore a self-sent message
        if sender_email == self.zulip_client.client.email:
            self.logger.debug("Ignoring message sent to resolved topic.")
            return

        # Ignore notification bot messages
        if sender_email == settings.ZULIP_NOTIFICATION_BOT_EMAIL:
            self.logger.debug("Ignoring message from notification bot.")
            return

        if not Ruleset.is_sender_zulip_admin(msg):
            # Allowlist check
            if not self.is_user_whitelisted(sender_id):
                self.logger.warning(f"Unauthorized sender: {sender_email}")
                # Send private msg to unauthorized user
                self.zulip_client.send_direct_notification(
                    user_id=sender_id,
                    message=_("You are not authorized to use this bot. Please contact an administrator.")
                )
                return
        else:
            self.logger.debug(f"Admin user sending message: {msg['sender_id']}")

        # Subcommand parsing and content cleanup
        command, subcommands, clean_content = self.command_router.get_subcommands(content)
        self.logger.debug(f"Extracted subcommands: {subcommands}")

        session_ai = SessionAI(msg, clean_content)
        session_id = session_ai.get_session_id()
        # Dispatch commands (updated for Zulip /command syntax)
        if command == 'ai':
            self.zulip_client.bot_typing(msg, True)
            self.command_router.route_command(msg, subcommands, session_ai.clean_message, session_ai)
            self.zulip_client.bot_typing(msg, False)
            return

        # Ignore unmentioned public messages
        if not Ruleset.should_respond_to_message(msg, content):
            self.logger.debug("Message not addressed to bot, ignoring.")
            return

        # Clean mentions if needed (only when not using /ai syntax)
        if not command:
            session_ai.clean_message = self._clean_mentions(clean_content)

        self.logger.debug(f"Cleaned message content: {content[:40]}")

        # Check token usage allowance
        if not Ruleset.can_consume_tokens(session_ai):
            reply = _('''**No Tokens Available**  

You have no tokens remaining. Please contact:  
- Your Zulip administrator  
- Or email [contact@zumind.ai](mailto:contact@zumind.ai) to purchase a subscription  

*Thank you for using the demo!*''')
            self.zulip_client.send_reply(reply=reply, session_ai=session_ai)
            return

        self.zulip_client.bot_typing(msg, True)
        session_ai.make_llm_ready()
        reply = None
        # Conversation/session memory & (optional) RAG handling
        # FIXME : memory = self.bot_ai.get_message_history(session_id)
        self.logger.debug(f"Session: {session_id}")
        metadata: AIUsageMetadata = None
        try:
            # Use RAG if enabled or requested, else normal chat
            if getattr(session_ai.bot_ai, "enable_rag", False) or ("rag" in subcommands):
                self.logger.info("RAG mode invoked.")
                rag_result = session_ai.bot_ai.rag_chain.invoke({"query": session_ai.clean_message})
                response = rag_result["result"]
                self.logger.debug(f"RAG raw result: {rag_result!r}")
            else:
                self.logger.debug(f"Passing to LangChain chatbot. Content: {session_ai.clean_message[:40]}")
                result = session_ai.bot_ai.send_to_ai(session_ai.clean_message, session_ai)
                response = session_ai.bot_ai.extract_result(result)

                # Initialize metadata and token logging
                metadata = None
                if hasattr(result, "response_metadata") and "token_usage" in result.response_metadata:
                    metadata = session_ai.bot_ai.store_chat_metadata(result)
                    usage = result.response_metadata["token_usage"]
                    self.logger.info(
                        f"TOKENS: Prompt: {usage.get('prompt_tokens', '?')}, "
                        f"Completion: {usage.get('completion_tokens', '?')}, "
                        f"Total: {usage.get('total_tokens', '?')}"
                    )
                else:
                    self.logger.info("No token usage information available.")

                # Prepare messages array (always use array for consistency)
                messages_to_send = []
                separator = "%%%_RIADVICE_MSG_BREP_%%%"

                if isinstance(response, tuple):
                    # Handle file upload
                    filename, binary = response
                    uploaded_file = self.zulip_client.send_file(
                        SimpleUploadedFile(name=filename, content=binary,
                                           content_type=result.headers.get("Content-type")))
                    messages_to_send.append(
                        _("Check out [this picture]({uploaded_file_url})!").format(
                            uploaded_file_url=uploaded_file['url']
                        )
                    )
                else:
                    # Handle text response (single or multiple parts)
                    if separator in response:
                        messages_to_send.extend(
                            chunk.strip()
                            for chunk in response.split(separator)
                            if chunk.strip()
                        )
                    else:
                        messages_to_send.append(response)

                # Send all messages and track IDs
                for i, message in enumerate(messages_to_send):
                    # Add part indicator if multiple messages
                    if len(messages_to_send) > 1:
                        message = f"**Part {i + 1}/{len(messages_to_send)}**\n{message}"

                    zulip_msg_id = self.zulip_client.send_reply(reply=message, session_ai=session_ai)

                    # Store message ID relationship
                    if metadata:
                        if i == 0:
                            AIUsageMetadata.objects.set_response_message_id(
                                origin_msg_id=metadata.origin_zulip_message_id,
                                response_msg_id=zulip_msg_id
                            )
                        else:
                            AIUsageMetadata.objects.add_followup_message(
                                origin_msg_id=metadata.origin_zulip_message_id,
                                followup_msg_id=zulip_msg_id,
                                sequence_number=i + 1
                            )

                self.logger.info(f"Sent {len(messages_to_send)} message(s) to {sender_email}")
        except Exception as e:
            self.logger.error(f"AI error: {e}", exc_info=True)
            reply = _("Sorry, there was a problem with the AI backend.")
            self.zulip_client.send_reply(reply=reply, session_ai=session_ai)

        finally:
            self.zulip_client.bot_typing(msg, False)
