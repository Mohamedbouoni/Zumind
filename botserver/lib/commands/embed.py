# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import os
import uuid
from pathlib import Path

import magic
from langchain_community.embeddings import OVHCloudEmbeddings
from langchain_core.documents import Document
from langchain_postgres import PGVector

from botserver.containers import injector
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.config import BotConfig
from botserver.lib.processors.pdf import PDFProcessor
from botserver.lib.session_ai import SessionAI
from botserver.lib.utils.ai_helper import generate_collection_name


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

        return None

    def create_embeddings(self, data: str, file: str, session_ai: SessionAI):
        detector = injector().language_detector()
        language = detector.detect_language_of(data)

        # FIXME: move collection to the upper level
        collection_name = generate_collection_name(os.path.basename(file))
        # openai_embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        bot_config: BotConfig = injector().config()
        ovh_api_key = bot_config.OVH_AI_ACCESS_TOKEN
        if ovh_api_key:
            ovhcloud_embeddings = OVHCloudEmbeddings(model_name="bge-multilingual-gemma2", region="kepler",
                                                     access_token=ovh_api_key)

            langchain_docs = [
                Document(
                    page_content=data,
                    metadata={'source'    : 'file',
                              'file_name' : os.path.basename(file),
                              'file_size' : os.path.getsize(file),
                              'zulip_user': session_ai.get_zulip_sender_id(),
                              'language'  : language.name,
                              'provider'  : 'ovhcloud',
                              'id'        : str(uuid.uuid4())}
                )
            ]

            vectorstore = PGVector(
                connection=self.get_sqlalchemy_connection_string(),
                embeddings=ovhcloud_embeddings,
                collection_name=collection_name,
                collection_metadata={'source': 'file'},
                pre_delete_collection=True,  # Important! Preserves existing data
            )
            vectorstore.add_documents(langchain_docs)
            # vectorstore.similarity_search("LangChain is a framework for LLM application")

    def get_sqlalchemy_connection_string(self) -> str:
        from django.conf import settings
        from urllib.parse import quote_plus

        db = settings.DATABASES["default"]
        return (
            f"postgresql://{quote_plus(db['USER'])}:{quote_plus(db['PASSWORD'])}@"
            f"{db.get('HOST', 'localhost')}:{db.get('PORT', '5432')}/{db['NAME']}"
        )
