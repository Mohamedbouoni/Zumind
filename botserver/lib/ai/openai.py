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

from django.conf import settings
from langchain_community.embeddings import OVHCloudEmbeddings
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langchain_postgres import PGVector
from lingua.lingua import Language
from openai import OpenAI
from requests import Response
from transformers import AutoTokenizer

from botserver.containers import injector
from botserver.lib.ai.base import ProviderBase
from botserver.lib.config import BotConfig
from botserver.lib.session_ai import SessionAI
from botserver.lib.utils.ai_helper import generate_collection_name
from botserver.models import AIUsageMetadata
from botserver.utils.database import DatabaseUtils


class OpenAIBackend(ProviderBase):
    """
    OpenAI LLM backend for LangChain. Handles all OpenAI-supported models.
    """
    PROVIDER_KEY = "openai"

    # Static OpenAI model definitions (could be dynamic if required)
    MODELS = {
        "gpt-4-turbo"  : {"model_name" : "gpt-4-turbo",
                          "enabled"    : True,
                          "description": "GPT-4 Turbo is the next generation of GPT-4, an older high-intelligence GPT model. It was designed to be a cheaper, better version of GPT-4. Today, we recommend using a newer model like GPT-4o.",
                          "type"       : "chat"},
        "gpt-3.5-turbo": {"model_name" : "gpt-3.5-turbo",
                          "enabled"    : True,
                          "description": "GPT-3.5 Turbo models can understand and generate natural language or code and have been optimized for chat using the Chat Completions API but work well for non-chat tasks as well. As of July 2024, use gpt-4o-mini in place of GPT-3.5 Turbo, as it is cheaper, more capable, multimodal, and just as fast. GPT-3.5 Turbo is still available for use in the API.",
                          "type"       : "chat"},
        "gpt-image-1"  : {"model_name" : "gpt-image-1",
                          "enabled"    : True,
                          "description": "GPT Image 1 is our new state-of-the-art image generation model. It is a natively multimodal language model that accepts both text and image inputs, and produces image outputs.",
                          "type"       : "text2image"}

    }

    MODELS_ALIASES = {"gpt-3.5-turbo-0125": "gpt-3.5-turbo"}

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        bot_config: BotConfig = injector().config()
        self.api_key = bot_config.OPENAI_API_KEY
        self.logger.info("Initialized with provided API key.")

    def build_llm(self, model_name: str, session_ai: SessionAI) -> ChatOpenAI:
        """
        Constructs and returns a ChatOpenAI instance for the given model name.
        """
        self.logger.info(f"Building LLM for model: {model_name}")
        if model_name not in self.MODELS:
            self.logger.error(f"Requested unknown OpenAI model: {model_name}")
            # raise ValueError(f"Unknown OpenAI model: {model_name}")
        # FIXME
        model_name = "gpt-3.5-turbo"
        # https://python.langchain.com/docs/integrations/chat/openai/
        # https://python.langchain.com/docs/integrations/llms/openai/
        # https://python.langchain.com/docs/integrations/text_embedding/
        # api_key=self.api_key removed temporarily since it is loaded from env by default
        llm = ChatOpenAI(
            temperature=settings.AI_TEMPERATURE,
            max_retries=settings.AI_MAX_RETRIES,
            max_tokens=settings.AI_MAX_TOKENS,
            model=model_name)
        self.logger.debug(f"Created ChatOpenAI instance for '{model_name}'")
        return llm

    def is_chat_model(self, model_name):
        return self.MODELS.get(model_name).get("type") == "chat"

    def is_image_generation(self, model_name):
        return self.MODELS.get(model_name).get('type') == 'text2image'

    def extract_zulip_message(self, result: AIMessage):
        model = self.MODELS.get(result.response_metadata.get("model_name"))
        if not model:
            model = self.MODELS.get(self.MODELS_ALIASES.get(result.response_metadata.get("model_name")))
        if model.get("type") == "chat":
            return result.content.strip()
        else:
            raise NotImplementedError("Model response not implemented")

    def save_ai_metadata(self, ai_message: AIMessage, ai_session: AIMessage):
        return AIUsageMetadata.objects.create_from_ai_message(
            ai_message=ai_message,
            ai_session=ai_session
        )

    def generate_embeddings(self, collection_name: str, data: str, file: str, session_ai: SessionAI,
                            language: Language, date: str):
        # openai_embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        tokenizer = AutoTokenizer.from_pretrained("BAAI/bge-multilingual-gemma2", use_fast=False)
        if self.api_key:
            ovhcloud_embeddings = OVHCloudEmbeddings(model_name="bge-multilingual-gemma2", region="kepler",
                                                     access_token=self.api_key)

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
                connection=DatabaseUtils.get_sqlalchemy_connection_string(),
                embeddings=ovhcloud_embeddings,
                collection_name=collection_name,
                collection_metadata={'source': 'file'},
                pre_delete_collection=True,  # Important! Preserves existing data
            )
            vectorstore.add_documents(langchain_docs)

    def list_models(self):
        """
        Lists all available OpenAI models.
        """
        self.logger.info("Listing all supported OpenAI models.")
        return list(self.MODELS.keys())

    def get_model_info(self, model_name: str):
        """
        Retrieves info for the specified OpenAI model.
        """
        self.logger.info(f"Getting info for model: {model_name}")
        return self.MODELS.get(model_name)

    def is_model_valid(self, model_name: str) -> bool:
        """
        Returns True if the specified model_name is available in OpenAI.
        """
        valid = model_name in self.MODELS
        self.logger.debug(f"Model '{model_name}' valid: {valid}")
        return valid

    def send_raw_api_call(self, content, session_ai: SessionAI) -> Response:
        if session_ai.get_ai_model() == "gpt-image-1":
            client = OpenAI(api_key=self.api_key)
            img = client.images.generate(
                model="gpt-image-1",
                prompt=content,
                background="auto",
                n=1,
                quality="high",
                size="1024x1024",
                output_format="png",
                moderation="auto",
            )
            return img
