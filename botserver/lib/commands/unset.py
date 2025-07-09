# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.utils.translation import gettext as _
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.session_ai import SessionAI
from botserver.models.constants import ConfigKey


class AIUnsetCommand(ZulipAICommand):
    command_name = "unset"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.logger.info(f"/ai unset command invoked: {content}")

        if not content:
            self.send_reply(session_ai=session_ai, response=_("❌ No key provided. Use `/ai unset [scope:]key`"))
            return

        # Scope detection
        if ":" in content:
            scope, key = content.strip().split(":", 1)
            scope = scope.strip().lower()
        else:
            # Default to session scope
            scope = "session"
            key = content.strip()

        key = key.strip().lower()

        # Supported keys
        valid_keys = {
            "temperature": float,
            "max_tokens" : int,
            "model"      : str,
            "provider"   : str,
        }

        if key not in valid_keys:
            self.send_reply(session_ai=session_ai, response=_("❌ Unknown config key: `{key}`").format(key=key))
            return

        # Scope application
        if scope == "app":
            self.send_reply(session_ai=session_ai, response=_("❌ Unsetting at the APP level is not allowed."))
            return
        else:
            context_scope = session_ai.get_session_id()  # default to session scope

        # Enum check
        config_key_enum = getattr(ConfigKey, key.upper(), None)
        if not config_key_enum:
            self.send_reply(session_ai=session_ai,
                            response=_("❌ Internal error: no ConfigKey enum for `{key}`.").format(key=key))
            return

        # Unset the configuration
        removed = session_ai.context.remove_context_config(
            key=config_key_enum.value,
            scope=context_scope
        )

        if removed:
            self.send_reply(
                session_ai=session_ai,
                response=_("✅ `{key}` unset in `{scope}` scope.").format(key=key, scope=scope)
            )
        else:
            self.send_reply(
                session_ai=session_ai,
                response=_("❌ Could not find `{key}` in `{scope}` scope to unset.").format(key=key, scope=scope)
            )
