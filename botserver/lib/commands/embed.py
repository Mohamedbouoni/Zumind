# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import datetime
from pathlib import Path

import magic

from botserver.containers import injector
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.processors.pdf import PDFProcessor
from botserver.lib.processors.word import WordProcessor
from botserver.lib.session_ai import SessionAI
from botserver.lib.utils.ai_helper import AIHelper
from botserver.lib.processors.file_processor import FileDataExtractor


class AIPromptCommand(ZulipAICommand):
    command_name = "embed"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        uploaded_files = self.zulip_client.extract_files_from_message(content)
        if uploaded_files:
            for zulip_file in uploaded_files:
                tmp_file = self.zulip_client.download_zulip_file(zulip_file)
                extracted_data = FileDataExtractor.get_content(tmp_file, self.zulip_client)
                self.create_embeddings(data=extracted_data, file=tmp_file, session_ai=session_ai)
                # Delete the file after processing and its direct parent directory
                (lambda f: f.unlink() and f.parent.rmdir() if f.exists() else None)(Path(tmp_file))

    def create_embeddings(self, data: str, file: str, session_ai: SessionAI):
        detector = injector().language_detector()
        language = detector.detect_language_of(data)
        provider = session_ai.bot_ai.get_provider_instance('ovhcloud')
        provider.generate_embeddings(data=data, file=file, session_ai=session_ai, language=language,
                                     collection_name=AIHelper.generate_id_for_file(file),
                                     date=datetime.datetime.now(datetime.timezone.utc).isoformat())
