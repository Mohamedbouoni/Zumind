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
from server.providers.ovhcloud import OVHCloudProvider
from server.providers.openai import OpenAIProvider


class CommandRouter:
    """
    Routes and executes commands sent to the Zulip bot.
    Handles admin, context, whitelist, and AI provider/model selection logic.
    """

    def __init__(self, db, zulip_client, bot_name, permissions_set_context, contexts, whitelist_set, ai):
        self.db = db
        self.zulip_client = zulip_client
        self.bot_name = bot_name
        self.permissions_set_context = permissions_set_context
        self.contexts = contexts
        self.whitelist_set = whitelist_set
        self.ai = ai

        # Register your AI providers here
        self.providers = {
            "ovhcloud": OVHCloudProvider(self.db),
            "openai"  : OpenAIProvider(self.db)
        }
        logging.info("[CommandRouter] Initialized with providers: %s", list(self.providers.keys()))

    # ----- Utility Methods -----

    def get_subcommands(self, content):
        """
        Extracts subcommands (e.g. !help, !ai) from the given message content.
        """
        logging.debug("[CommandRouter] Extracting subcommands from content: '%s'", content)
        subcommands = [w.lower().replace("!", "") for w in content.strip().split() if w.startswith("!")]
        logging.debug("[CommandRouter] Subcommands found: %s", subcommands)
        return subcommands

    def remove_subcommands(self, content, subcommands):
        """
        Removes subcommands from content string, returning only the "plain" text.
        """
        logging.debug("[CommandRouter] Removing subcommands %s from content: '%s'", subcommands, content)
        for subcommand in subcommands:
            content = re.sub(f"!{subcommand} ", "", content, flags=re.IGNORECASE).strip()
            content = re.sub(f"!{subcommand}", "", content, flags=re.IGNORECASE).strip()
        logging.debug("[CommandRouter] Content after removal: '%s'", content)
        return content

    def is_admin(self, client, msg):
        """
        Checks if the message sender is an admin.
        """
        sender_id = msg.get("sender_id")
        logging.debug("[CommandRouter] Checking admin status for sender_id: %s", sender_id)
        member = client.get_user_by_id(sender_id)
        is_admin = member.get("user", {}).get("is_admin")
        logging.debug("[CommandRouter] is_admin=%s", is_admin)
        return is_admin

    def print_help(self, msg, version):
        logging.info("[CommandRouter] Sending help message (version: %s)", version)
        help_message = f"""# AI Assistant

This is a chatbot assistant supporting multiple AI providers (OpenAI, OVHcloud Mistral, etc.).
It uses your selected model to generate replies.

## How to use

Mention the bot, e.g. `@**{self.bot_name}** hello!`, or send a private message.

## Subcommands

**General**
- `!help` — Show this help message

**AI provider/model management**
- `!ai providers` — List all available AI providers
- `!ai provider` — Show current provider
- `!ai provider <provider>` — Set provider (e.g. `openai`, `ovhcloud`)
- `!ai models` — List models for the current provider
- `!ai model` — Show current model
- `!ai model <model name>` — Set current model for provider

**Context management**
- `!contexts` — List all available contexts and their values
- `!set context <name> <value>` — Upsert a context (e.g. `!set context cicada Cicada is a business wallet`)
- `!unset context <name>` — Delete a context

**Other**
- `!new` — Start a new conversation (clear previous context)
- `!me` — Show your user settings (if implemented)
- `!whitelist add/remove <email>` — (Admin) Add or remove an email from the whitelist

---

**Examples:**
- `@{self.bot_name} !ai provider openai !ai model gpt-4o What's the weather today?`
- `@{self.bot_name} !contexts`
- `@{self.bot_name} !set context cicada Cicada is a business wallet`
- `@{self.bot_name} !new Hello!`

Bot version: {version}
        """
        self.zulip_client.send_reply(help_message, msg)

    # ----- Context and Whitelist Commands -----

    def process_set(self, client, msg, subcommands, content):
        logging.info("[CommandRouter] process_set called by sender %s with content: %s", msg.get('sender_email'),
                     content)
        chunks = content.strip().split()
        if len(chunks) < 3:
            logging.warning("[CommandRouter] Not enough arguments to !set command: %s", content)
            return
        context_name = chunks[1].lower()
        disabled = ["topic", "stream", "new", "help", "contexts", "set", "unset", "me", "admin", "stats"]
        if context_name in disabled:
            logging.warning("[CommandRouter] Attempt to set a disabled context: %s", context_name)
            self.zulip_client.send_reply(f"Sorry, you can't set context for {context_name}", msg)
            return
        if self.permissions_set_context == "admin" and not self.is_admin(client, msg):
            logging.warning("[CommandRouter] Non-admin tried to set context: %s", context_name)
            self.zulip_client.send_reply("Sorry, only admins can un/set contexts", msg)
            return
        context_value = " ".join(chunks[2:])
        self.db.upsert_context(context_name, context_value)
        logging.info("[CommandRouter] Set context: %s = %s", context_name, context_value)
        self.zulip_client.send_reply(f"I have set !{context_name} to: {context_value}", msg)

    def process_unset(self, client, msg, subcommands, content):
        logging.info("[CommandRouter] process_unset called by sender %s with content: %s", msg.get('sender_email'),
                     content)
        chunks = content.strip().split()
        if len(chunks) < 2:
            logging.warning("[CommandRouter] Not enough arguments to !unset command: %s", content)
            return
        context_name = chunks[1].lower()
        if self.permissions_set_context == "admin" and not self.is_admin(client, msg):
            logging.warning("[CommandRouter] Non-admin tried to unset context: %s", context_name)
            self.zulip_client.send_reply("Sorry, only admins can un/set contexts", msg)
            return
        self.db.delete_context(context_name)
        logging.info("[CommandRouter] Unset context: %s", context_name)
        self.zulip_client.send_reply(f"I have unset !{context_name}", msg)

    def process_whitelist(self, client, msg, subcommands, content):
        logging.info("[CommandRouter] process_whitelist called by sender %s with content: %s", msg.get('sender_email'),
                     content)
        chunks = content.strip().split()
        if len(chunks) < 3:
            logging.warning("[CommandRouter] Not enough arguments for whitelist command: %s", content)
            self.zulip_client.send_reply(
                "Invalid whitelist command. Use '!whitelist add <email>' or '!whitelist remove <email>'", msg)
            return
        action, email = chunks[1], chunks[2]
        if action == "add" and self.is_admin(client, msg):
            self.whitelist_set.add(email)
            logging.info("[CommandRouter] Added %s to whitelist", email)
            self.zulip_client.send_reply(f"Added {email} to the whitelist.", msg)
        elif action == "remove" and self.is_admin(client, msg):
            self.whitelist_set.remove(email)
            logging.info("[CommandRouter] Removed %s from whitelist", email)
            self.zulip_client.send_reply(f"Removed {email} from the whitelist.", msg)
        else:
            logging.warning("[CommandRouter] Invalid whitelist action or insufficient permissions: %s", content)
            self.zulip_client.send_reply("Invalid command or insufficient permissions.", msg)

    # ----- AI Provider/Model Command -----

    def process_ai(self, client, msg, subcommands, content):
        """
        Handle !ai subcommands.
        Usage:
          !ai providers               -> List all providers
          !ai provider [name]         -> Show/set provider
          !ai models                  -> List models for current provider
          !ai model [name]            -> Show/set model for current provider
        """
        logging.info("[CommandRouter] process_ai called by sender %s with content: %s", msg.get('sender_email'),
                     content)
        chunks = content.strip().split()
        logging.debug("[CommandRouter] chunks: %s", chunks)
        # Allow both: "!ai models" or just "models"
        if chunks and chunks[0].lower() == "!ai":
            chunks = chunks[1:]
        if not chunks:
            logging.warning("[CommandRouter] Not enough arguments for !ai command: %s", content)
            self.zulip_client.send_reply("Usage: !ai [providers|provider|models|model] [value]", msg)
            return

        cmd = chunks[0].lower()
        provider_key = self.db.get_user_setting("ai_provider") or "ovhcloud"
        provider_handler = self.providers.get(provider_key, self.providers["ovhcloud"])
        logging.debug("[CommandRouter] AI command: %s, Provider: %s", cmd, provider_key)

        if cmd == "providers":
            providers_list = list(self.providers.keys())
            logging.info("[CommandRouter] Listing providers: %s", providers_list)
            self.zulip_client.send_reply("Available providers:\n- " + "\n- ".join(providers_list), msg)
        elif cmd == "provider":
            if len(chunks) == 1:
                logging.info("[CommandRouter] Showing current provider: %s", provider_key)
                self.zulip_client.send_reply(f"Current provider: **{provider_key}**", msg)
            else:
                new_provider = chunks[1].lower()
                if new_provider in self.providers:
                    self.db.set_user_setting("ai_provider", new_provider)
                    self.ai.configure_provider(new_provider)
                    logging.info("[CommandRouter] Changed provider to %s", new_provider)
                    self.zulip_client.send_reply(f"Provider set to **{new_provider}**", msg)
                else:
                    logging.warning("[CommandRouter] Unknown provider: %s", new_provider)
                    self.zulip_client.send_reply(f"Unknown provider: {new_provider}", msg)
        elif cmd == "models":
            models_list = provider_handler.list_models()
            logging.info("[CommandRouter] Listing models for provider %s: %s", provider_key, models_list)
            self.zulip_client.send_reply(
                f"Available models for provider **{provider_key}**:\n" + "\n".join(models_list),
                msg)
        elif cmd == "model":
            if len(chunks) == 1:
                current_model = self.db.get_user_setting(f"{provider_key}_model")
                logging.info("[CommandRouter] Showing current model for provider %s: %s", provider_key, current_model)
                self.zulip_client.send_reply(f"Current model: **{current_model or 'not set'}**", msg)
            else:
                model_name = " ".join(chunks[1:])
                if provider_handler.is_model_valid(model_name):
                    self.db.set_user_setting(f"{provider_key}_model", model_name)
                    self.ai.configure_model(model_name)
                    logging.info("[CommandRouter] Changed model to %s for provider %s", model_name, provider_key)
                    self.zulip_client.send_reply(f"Model set to **{model_name}** for {provider_key}", msg)
                else:
                    logging.warning("[CommandRouter] Attempt to set unavailable model: %s", model_name)
                    self.zulip_client.send_reply(f"Model not available: {model_name}", msg)
        else:
            logging.warning("[CommandRouter] Unknown AI subcommand: %s", cmd)
            self.zulip_client.send_reply(
                "Unknown AI command. Use `!ai providers`, `!ai provider`, `!ai models`, or `!ai model`.", msg)

    # ----- Command Dispatcher -----

    def handle_command(self, command, **kwargs):
        """
        Route to the right command handler, e.g., 'help', 'set', etc.
        """
        logging.debug("[CommandRouter] handle_command called for command: %s, kwargs: %s", command, kwargs)
        method = getattr(self, f"process_{command}", None)
        if method:
            logging.info("[CommandRouter] Dispatching to handler: process_%s", command)
            return method(**kwargs)
        else:
            logging.warning("[CommandRouter] No handler found for command: %s", command)
        # If no known handler, do nothing or show help (optionally)
