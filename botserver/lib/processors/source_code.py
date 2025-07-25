# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botserver.lib.processors.base import BaseFileProcessor
from botserver.lib.zulip_client import ZulipBotClient
import os


class SourceCodeProcessor(BaseFileProcessor):
    def __init__(self, zulip_client: ZulipBotClient, file: str, language: str = ""):
        super().__init__(zulip_client, file)
        self.zulip_client = zulip_client
        self.file = file
        self.language = language or "text"

    def process(self) -> str:
        try:
            code = ''
            with open(self.file, 'r', encoding='utf-8') as f:
                code = f.read()
            # Sanitize or truncate large files if needed
            return f"```{self.language}\n{code.strip()}\n```"
        except Exception as e:
            return f"⚠️ Error reading file `{os.path.basename(self.file)}`: {str(e)}"
