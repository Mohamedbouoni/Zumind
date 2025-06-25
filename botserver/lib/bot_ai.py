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
import importlib
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories.sql import SQLChatMessageHistory
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OVHCloudEmbeddings
from langchain.chains import RetrievalQA
from django.conf import settings

PROVIDER_REGISTRY = {
    "openai"  : "botserver.lib.ai.openai.OpenAIBackend",
    "ovhcloud": "botserver.lib.ai.ovhcloud.OVHCloudBackend"
}

class BotAI:
    """
    Dynamic LLM backend supporting multiple providers/models.
    Handles chat, provider/model switching, and optional RAG setup.
    """

    def __init__(self, default_model_name, bot_prompt, default_provider="ovhcloud"):
        self.logger = logging.getLogger(__name__)
        self.bot_prompt = bot_prompt
        self.default_provider = default_provider
        self.default_model_name = default_model_name
        self.default_api_key = "TO_LOAD_FROM_ENV"
        self.provider = None
        self.model_name = None
        self.api_key = None
        self.llm = None
        self.prompt = None
        self.chatbot = None
        self._provider_backend = None
        self.enable_rag = False
        self.rag_chain = None
        self._provider_cache = {}
        # Startup setup
        self.logger.info("Initializing BotAI...")
        self.configure_provider(self.default_provider, self.default_model_name, self.default_api_key)
        self._maybe_enable_rag()

    @staticmethod
    def get_providers():
        return PROVIDER_REGISTRY

    def _load_provider_backend(self, provider_key):
        self.logger.debug(f"Loading provider backend for: {provider_key}")
        provider_path = PROVIDER_REGISTRY.get(provider_key)
        if not provider_path:
            self.logger.error(f"Unknown provider: {provider_key}")
            raise ValueError(f"Unknown provider: {provider_key}")
        module_path, class_name = provider_path.rsplit('.', 1)
        module = importlib.import_module(module_path)
        backend_cls = getattr(module, class_name)
        self.logger.info(f"Provider backend {class_name} loaded from {module_path}")
        return backend_cls

    def configure_provider(self, provider, model_name=None, api_key=None):
        self.logger.info(f"Configuring provider: {provider} (model={model_name}, key={'***' if api_key else 'None'})")
        backend_cls = self._load_provider_backend(provider)
        self._provider_backend = backend_cls()
        self.provider = provider
        self.model_name = model_name or self.default_model_name
        self.api_key = api_key or self.default_api_key
        self._build_llm()
        self._maybe_enable_rag()

    def configure_model(self, model_name):
        self.logger.info(f"Switching model to: {model_name}")
        self.model_name = model_name
        self._build_llm()

    def _build_llm(self):
        self.logger.info(f"Building LLM for provider={self.provider}, model={self.model_name}")
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", self.bot_prompt + " The conversation history is {history}."),
            ("human", "{input}"),
        ])
        # TODO: should load the model name from the user / ai_session settings
        self.llm = self._provider_backend.build_llm(self.model_name, self.prompt)
        self.conversation_chain = self.prompt | self.llm
        self.chatbot = RunnableWithMessageHistory(
            self.conversation_chain,
            self.get_message_history,
            input_messages_key="input",
            history_messages_key="history"
        )

    def _maybe_enable_rag(self):
        # OVHcloud/mistral only for now
        import os
        self.enable_rag = bool(int(os.environ.get("ENABLE_RAG", "0")))
        if self.enable_rag and hasattr(self._provider_backend, "build_rag_chain"):
            self.logger.info("RAG mode enabled. Initializing RAG backend.")
            self.rag_chain = self._provider_backend.build_rag_chain(self.llm)
        else:
            self.logger.debug("RAG mode not enabled or provider does not support RAG.")

    def get_message_history(self, session_id):
        self.logger.debug(f"Getting message history for session: {session_id}")
        """Get PostgreSQL-based chat message history for Django"""
        # Construct a PostgreSQL connection string from Django settings
        connection_string = (
            f"postgresql://{settings.DATABASES['default']['USER']}:"
            f"{settings.DATABASES['default']['PASSWORD']}@"
            f"{settings.DATABASES['default']['HOST']}:"
            f"{settings.DATABASES['default']['PORT']}/"
            f"{settings.DATABASES['default']['NAME']}"
        )

        return SQLChatMessageHistory(
            session_id=session_id,
            connection_string=connection_string
        )

    def chat(self, content, session_id):
        self.logger.info(f"Processing chat for session {session_id}. Content: {content[:40]}...")
        result = self.chatbot.invoke({"input": content}, config={"configurable": {"session_id": session_id}})
        self.logger.debug(f"Chat result: {result}")
        return result

    def chat_rag(self, content):
        if not self.enable_rag or not self.rag_chain:
            self.logger.warning("RAG requested but not enabled or configured.")
            raise RuntimeError("RAG is not enabled or not properly configured.")
        self.logger.info("Processing chat using RAG backend.")
        rag_result = self.rag_chain.invoke({"query": content})
        self.logger.debug(f"RAG result: {rag_result}")
        return rag_result["result"]

    def list_providers(self):
        self.logger.debug("Listing available providers.")
        return list(PROVIDER_REGISTRY.keys())

    def list_models(self):
        self.logger.debug("Listing models for current provider.")
        return self._provider_backend.list_models()

    def get_model_info(self, model_name):
        self.logger.debug(f"Getting info for model: {model_name}")
        return self._provider_backend.get_model_info(model_name)


    def get_provider_instance(self, key):
        if key not in self._provider_cache:
            cls = self._load_provider_backend(key)
            self._provider_cache[key] = cls()
        return self._provider_cache[key]