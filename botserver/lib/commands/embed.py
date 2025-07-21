# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import uuid

from langchain_community.embeddings import OVHCloudEmbeddings
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector

from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.session_ai import SessionAI


class AIPromptCommand(ZulipAICommand):
    command_name = "embed"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        COLLECTION_NAME = "ai_documents_collection"  # Your custom collection name
        # embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        openai_embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        ovhcloud_embeddings = OVHCloudEmbeddings(model_name="multilingual-e5-base", region="kepler",
                                                 access_token="MyAccessToken"
                                                 )
        docs = [
            {"raw_text": "LangChain is a framework for LLM applications...", "source_type": "web"}
        ]

        langchain_docs = [
            Document(
                page_content=doc["raw_text"],
                metadata={"source": doc["source_type"], "id": str(uuid.uuid4())}
            ) for doc in docs
        ]

        vectorstore = PGVector(
            connection=self.get_sqlalchemy_connection_string(),
            embeddings=ovhcloud_embeddings,
            collection_name=COLLECTION_NAME,
            pre_delete_collection=True,  # Important! Preserves existing data
        )

        # table_name = "ai_documents",  # Your table name
        # embedding_column_name = "embedding",  # Your vector column
        # id_column_name = "id",  # Your UUID column
        # text_column_name = "raw_text",
        # source = "web"

        # Insert into your existing table
        vectorstore.add_documents(langchain_docs)
        vectorstore.similarity_search("LangChain is a framework for LLM application")

    def get_sqlalchemy_connection_string(self) -> str:
        from django.conf import settings
        from urllib.parse import quote_plus

        db = settings.DATABASES["default"]
        return (
            f"postgresql://{quote_plus(db['USER'])}:{quote_plus(db['PASSWORD'])}@"
            f"{db.get('HOST', 'localhost')}:{db.get('PORT', '5432')}/{db['NAME']}"
        )
