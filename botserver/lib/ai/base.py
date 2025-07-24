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
import os
import uuid
from typing import List

from langchain.schema import Document
from langchain_core.messages import AIMessage
from lingua.lingua import Language

from botserver.lib.session_ai import SessionAI

logger = logging.getLogger(__name__)


class ProviderBase:
    """
    Abstract base class for AI providers. All backends must implement these methods.
    https://python.langchain.com/docs/integrations/providers/all/
    """

    def build_llm(self, model_name, session_ai: SessionAI):
        """
        Should return an initialized LLM for the backend.
        """
        logger.error("build_llm() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement build_llm().")

    def list_models(self):
        """
        Should return a list of supported models for the backend.
        """
        logger.error("list_models() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement list_models().")

    def get_model_info(self, model_name):
        """
        Should return a dict/info about a specific model.
        """
        logger.error("get_model_info() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement get_model_info().")

    def is_model_valid(self, model_name):
        """
        Returns True if the model_name is valid for this provider, else False.
        """
        logger.debug(f"Checking model validity for '{model_name}'.")
        raise NotImplementedError("Provider must implement is_model_valid().")

    def extract_zulip_message(self, result: AIMessage):
        """
        Should return a raw result to be sent to zulip.
        """
        logger.error("extract_zulip_message() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement extract_zulip_message().")

    def is_chat_model(self, model_name):
        """
        Should return if the used model is a chat model
        """
        logger.error("is_chat_model() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement is_chat_model().")

    def is_image_generation(self, model_name):
        """
        Should return if the used model is an image generation model
        """
        logger.error("is_image_generation() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement is_image_generation().")

    def count_tokens(self, text: str):
        """
        Should return the number of tokens
        """
        logger.error("count_tokens() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement count_tokens().")

    def encode(self, text: str) -> List[int]:
        return self.tokenizer.encode(text)

    def decode(self, tokens: List[int]) -> str:
        return self.tokenizer.decode(tokens)

    def build_langchain_docs(
            self,
            data: str,
            file_path: str,
            language: Language,
            tokenizer,
            session_ai: SessionAI,
            document_id: str,
            collection_name: str,
            provider: str
    ) -> List[Document]:
        # Split the text into token-safe chunks
        chunks = self.split_text_by_tokens(data, tokenizer)

        # Gather common metadata
        base_metadata = {
            'source'     : 'file',
            'file_name'  : os.path.basename(file_path),
            'file_size'  : os.path.getsize(file_path),
            'zulip_user' : session_ai.get_zulip_sender_id(),
            'language'   : language.name,
            'provider'   : provider,
            'document_id': document_id,
            'parent_id'  : collection_name,
        }

        # Build Document objects with metadata for each chunk
        langchain_docs = []
        for i, chunk in enumerate(chunks):
            metadata = base_metadata.copy()
            metadata["chunk_id"] = i
            metadata["id"] = str(uuid.uuid4())  # per-chunk ID (optional but useful)

            langchain_docs.append(Document(
                page_content=chunk,
                metadata=metadata
            ))

        return langchain_docs

    def split_text_by_tokens(self, text: str, tokenizer, max_len: int = 1024, overlap: int = 124) -> List[str]:
        splits: List[str] = []
        input_ids = tokenizer.encode(text)

        start = 0
        while start < len(input_ids):
            end = min(start + max_len, len(input_ids))
            chunk = input_ids[start:end]
            splits.append(tokenizer.decode(chunk))
            start += max_len - overlap

        return splits

    def generate_embeddings(self, collection_name: str, data: str, file: str, session_ai: SessionAI,
                            language: Language, date: str):
        """
          Should return the id of the embeddings
          """
        logger.error("generate_embeddings() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement generate_embeddings().")

    def save_ai_metadata(self, ai_message: AIMessage, ai_session: AIMessage):
        logger.error("save_ai_metadata() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement save_ai_metadata().")

    def get_sqlalchemy_connection_string(self) -> str:
        from django.conf import settings
        from urllib.parse import quote_plus

        db = settings.DATABASES["default"]
        return (
            f"postgresql://{quote_plus(db['USER'])}:{quote_plus(db['PASSWORD'])}@"
            f"{db.get('HOST', 'localhost')}:{db.get('PORT', '5432')}/{db['NAME']}"
        )
