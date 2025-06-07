import logging
from utils.providers.ovhcloud import OVHCloudProvider
from utils.providers.openai import OpenAIProvider
import re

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
            "openai": OpenAIProvider(self.db)
        }

    # ----- Utility Methods -----

    def get_subcommands(self, content):
        """
        Extracts subcommands (e.g. !help, !ai) from the given message content.
        """
        return [w.lower().replace("!", "") for w in content.strip().split() if w.startswith("!")]

    def remove_subcommands(self, content, subcommands):
        """
        Removes subcommands from content string, returning only the "plain" text.
        """
        for subcommand in subcommands:
            content = re.sub(f"!{subcommand} ", "", content, flags=re.IGNORECASE).strip()
            content = re.sub(f"!{subcommand}", "", content, flags=re.IGNORECASE).strip()
        return content

    def is_admin(self, client, msg):
        """
        Checks if the message sender is an admin.
        """
        member = client.get_user_by_id(msg["sender_id"])
        return member.get("user", {}).get("is_admin")

    def print_help(self, msg, version):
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
        chunks = content.strip().split()
        if len(chunks) < 3: return
        context_name = chunks[1].lower()
        disabled = ["topic","stream","new","help","contexts","set","unset","me","admin","stats"]
        if context_name in disabled:
            self.zulip_client.send_reply(f"Sorry, you can't set context for {context_name}", msg)
            return
        if self.permissions_set_context == "admin" and not self.is_admin(client, msg):
            self.zulip_client.send_reply("Sorry, only admins can un/set contexts", msg)
            return
        context_value = " ".join(chunks[2:])
        self.db.upsert_context(context_name, context_value)
        self.zulip_client.send_reply(f"I have set !{context_name} to: {context_value}", msg)

    def process_unset(self, client, msg, subcommands, content):
        chunks = content.strip().split()
        if len(chunks) < 2: return
        context_name = chunks[1].lower()
        if self.permissions_set_context == "admin" and not self.is_admin(client, msg):
            self.zulip_client.send_reply("Sorry, only admins can un/set contexts", msg)
            return
        self.db.delete_context(context_name)
        self.zulip_client.send_reply(f"I have unset !{context_name}", msg)

    def process_whitelist(self, client, msg, subcommands, content):
        chunks = content.strip().split()
        if len(chunks) < 3:
            self.zulip_client.send_reply(
                "Invalid whitelist command. Use '!whitelist add <email>' or '!whitelist remove <email>'", msg)
            return
        action, email = chunks[1], chunks[2]
        if action == "add" and self.is_admin(client, msg):
            self.whitelist_set.add(email)
            self.zulip_client.send_reply(f"Added {email} to the whitelist.", msg)
        elif action == "remove" and self.is_admin(client, msg):
            self.whitelist_set.remove(email)
            self.zulip_client.send_reply(f"Removed {email} from the whitelist.", msg)
        else:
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
        chunks = content.strip().split()
        if len(chunks) < 2:
            self.zulip_client.send_reply("Usage: !ai [providers|provider|models|model] [value]", msg)
            return

        cmd = chunks[1]
        provider_key = self.db.get_user_setting("ai_provider") or "ovhcloud"
        provider_handler = self.providers.get(provider_key, self.providers["ovhcloud"])

        if cmd == "providers":
            self.zulip_client.send_reply("Available providers:\n- " + "\n- ".join(self.providers.keys()), msg)
        elif cmd == "provider":
            if len(chunks) == 2:
                self.zulip_client.send_reply(f"Current provider: **{provider_key}**", msg)
            else:
                new_provider = chunks[2].lower()
                if new_provider in self.providers:
                    self.db.set_user_setting("ai_provider", new_provider)
                    self.ai.configure_provider(new_provider)
                    self.zulip_client.send_reply(f"Provider set to **{new_provider}**", msg)
                else:
                    self.zulip_client.send_reply(f"Unknown provider: {new_provider}", msg)
        elif cmd == "models":
            models_list = provider_handler.list_models()
            self.zulip_client.send_reply(
                f"Available models for provider **{provider_key}**:\n" + "\n".join(models_list),
                msg)
        elif cmd == "model":
            if len(chunks) == 2:
                current_model = self.db.get_user_setting(f"{provider_key}_model")
                self.zulip_client.send_reply(f"Current model: **{current_model or 'not set'}**", msg)
            else:
                model_name = " ".join(chunks[2:])
                if provider_handler.is_model_valid(model_name):
                    self.db.set_user_setting(f"{provider_key}_model", model_name)
                    self.ai.configure_model(model_name)
                    self.zulip_client.send_reply(f"Model set to **{model_name}** for {provider_key}", msg)
                else:
                    self.zulip_client.send_reply(f"Model not available: {model_name}", msg)
        else:
            self.zulip_client.send_reply("Unknown AI command. Use `!ai providers`, `!ai provider`, `!ai models`, or `!ai model`.", msg)

    # ----- Command Dispatcher -----

    def handle_command(self, command, **kwargs):
        """
        Route to the right command handler, e.g., 'help', 'set', etc.
        """
        method = getattr(self, f"process_{command}", None)
        if method:
            return method(**kwargs)
        # Unknown command: do nothing or show help
