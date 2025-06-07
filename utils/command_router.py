import logging

class CommandRouter:
    def __init__(self, db, zulip_client, bot_name, permissions_set_context, contexts, whitelist_set):
        self.db = db
        self.zulip_client = zulip_client
        self.bot_name = bot_name
        self.permissions_set_context = permissions_set_context
        self.contexts = contexts
        self.whitelist_set = whitelist_set

    def get_subcommands(self, content):
        return [w.lower().replace("!", "") for w in content.strip().split() if w.startswith("!")]

    def remove_subcommands(self, content, subcommands):
        import re
        for subcommand in subcommands:
            content = re.sub(f"!{subcommand} ", "", content, flags=re.IGNORECASE).strip()
            content = re.sub(f"!{subcommand}", "", content, flags=re.IGNORECASE).strip()
        return content

    def is_admin(self, client, msg):
        member = client.get_user_by_id(msg["sender_id"])
        return member.get("user", {}).get("is_admin")

    def print_help(self, msg, version):
        help_message = f"""# Zulip AI Assistant
This is a chatbot assistant powered by OVHcloud AI using LangChain.

## How to use

To use the bot, simply mention it in a message, e.g. @**{self.bot_name}** hello!.
...
Bot version: {version}
"""
        self.zulip_client.send_reply(help_message, msg)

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

    def handle_command(self, command, **kwargs):
        # Route to the right command handler, e.g., 'help', 'set', etc.
        method = getattr(self, f"process_{command}", None)
        if method:
            return method(**kwargs)
        # Unknown command: do nothing or show help

