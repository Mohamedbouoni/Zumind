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
from botserver.lib.processors.base import BaseFileProcessor
from botserver.lib.processors.pdf import PDFProcessor
from botserver.lib.processors.word import WordProcessor
from botserver.lib.session_ai import SessionAI
from botserver.lib.utils.ai_helper import AIHelper


class AIPromptCommand(ZulipAICommand):
    command_name = "embed"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        uploaded_files = self.zulip_client.extract_files_from_message(content)
        if uploaded_files:
            for zulip_file in uploaded_files:
                tmp_file = self.zulip_client.download_zulip_file(zulip_file)
                extracted_data = self.process_file(tmp_file)
                self.create_embeddings(data=extracted_data, file=tmp_file, session_ai=session_ai)
                # Delete the file after processing and its direct parent directory
                (lambda f: f.unlink() and f.parent.rmdir() if f.exists() else None)(Path(tmp_file))

    def process_file(self, zulip_file: str) -> str | None:
        kind = magic.from_file(zulip_file, mime=True)
        match kind:
            case 'application/pdf':
                processor = PDFProcessor(zulip_client=self.zulip_client, file=zulip_file)
                return processor.process()
            case 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
                processor = WordProcessor(zulip_client=self.zulip_client, file=zulip_file)
                return processor.process()

        return None

    def create_embeddings(self, data: str, file: str, session_ai: SessionAI):
        detector = injector().language_detector()
        language = detector.detect_language_of(data)
        provider = session_ai.bot_ai.get_provider_instance('ovhcloud')
        provider.generate_embeddings(data=data, file=file, session_ai=session_ai, language=language,
                                     collection_name=AIHelper.generate_id_for_file(file),
                                     date=datetime.datetime.now(datetime.timezone.utc).isoformat())

    def get_sqlalchemy_connection_string(self) -> str:
        from django.conf import settings
        from urllib.parse import quote_plus

        db = settings.DATABASES["default"]
        return (
            f"postgresql://{quote_plus(db['USER'])}:{quote_plus(db['PASSWORD'])}@"
            f"{db.get('HOST', 'localhost')}:{db.get('PORT', '5432')}/{db['NAME']}"
        )
