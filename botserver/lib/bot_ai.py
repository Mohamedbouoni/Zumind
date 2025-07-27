# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import importlib
import logging
import os
import re
from typing import Any, Dict, List

from langchain.chains import RetrievalQA
from langchain.schema.runnable import RunnableMap
from langchain_community.chat_message_histories.sql import SQLChatMessageHistory
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from requests import Response

from botserver.lib.processors.file_processor import FileDataExtractor
from botserver.lib.session_ai import SessionAI
from botserver.models import AIUsageMetadata
from botserver.utils.database import DatabaseUtils

PROVIDER_REGISTRY = {
    "openai"   : "botserver.lib.ai.openai.OpenAIBackend",
    "ovhcloud" : "botserver.lib.ai.ovhcloud.OVHCloudBackend",
    "stability": "botserver.lib.ai.stability.StabilityBackend"
}


class BotAI:
    """
    Dynamic LLM backend supporting multiple providers/models.
    Handles chat, provider/model switching, and optional RAG setup.
    """

    def __init__(self, session_ai: SessionAI):
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initializing BotAI...")
        self.provider = None
        self.model_name = None
        self.llm = None
        self.prompt = None
        self.chatbot = None
        self._provider_backend = None
        self.enable_rag = False
        self.rag_chain = None
        self.session_ai = session_ai
        self._provider_cache = {}

    def fetch_data_and_build_llm(self):
        self.session_ai.files = self.get_file_or_link_content()
        self.configure_provider(self.session_ai.get_ai_provider(), self.session_ai.get_ai_model())
        self.logger.info("Fetching uploaded files then sending signale to build llm...")

    @staticmethod
    def get_providers():
        return PROVIDER_REGISTRY

    def get_file_or_link_content(self) -> List[Dict[str, Any]]:
        from botserver.containers import injector
        from botserver.lib.zulip_client import ZulipBotClient

        zulip_client: ZulipBotClient = injector().zulip_client()
        uploaded_files = zulip_client.extract_files_from_message(self.session_ai.clean_message)
        files = []

        if uploaded_files:
            for zulip_file in uploaded_files:
                tmp_file = zulip_client.download_zulip_file(zulip_file)
                filename = os.path.basename(tmp_file)
                content = FileDataExtractor.get_content(tmp_file, zulip_client)
                files.append({
                    "filename": filename,
                    "content" : content
                })
                pattern = rf'\[([^\]]+)]\s*\(\s*{re.escape(zulip_file)}[^)]*\)'
                replacement = r'[\1]'

                self.session_ai.clean_message = re.sub(
                    pattern,
                    replacement,
                    self.session_ai.clean_message,
                    flags=re.DOTALL
                )

        return files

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

    def configure_provider(self, provider, model_name=None):
        self.logger.info(f"Configuring provider: {provider} (model={model_name})")
        backend_cls = self._load_provider_backend(provider)
        self._provider_backend = backend_cls()
        self.provider = provider
        self.model_name = model_name
        self._build_llm()
        self._maybe_enable_rag()

    def configure_model(self, model_name):
        self.logger.info(f"Switching model to: {model_name}")
        self.model_name = model_name
        if self._provider_backend.is_chat_model(self.model_name):
            self._build_llm()

    def _build_llm(self):
        self.logger.info(f"Building LLM for provider={self.provider}, model={self.model_name}")

        # Helper function to escape curly braces except for specified variables
        def escape_curlies(text, keep_vars=None):
            keep_vars = keep_vars or []
            # Temporarily replace the variables we want to keep
            for var in keep_vars:
                text = text.replace(f"{{{var}}}", f"__TEMP_{var}__")
            # Escape all other curly braces
            text = text.replace("{", "{{").replace("}", "}}")
            # Restore the variables we want to keep
            for var in keep_vars:
                text = text.replace(f"__TEMP_{var}__", f"{{{var}}}")
            return text

        def generate_file_blocks():
            return "\n\n".join(
                f"Extracted from **{file['filename']}**:\n{escape_curlies(file['content'])}"
                for file in self.session_ai.files
            )

        base_prompt = escape_curlies(self.session_ai.get_ai_prompt())

        if self.session_ai.files:
            base_prompt += "\n\nThe following files were provided:\n" + generate_file_blocks()

        full_system_prompt = (
                base_prompt +
                "\n\nThe retrieved context is:\n{context}" +
                "\n\nThe conversation history is:\n{history}"
        )

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", full_system_prompt),
            ("human", "{input}")
        ])

        self.llm = self._provider_backend.build_llm(self.model_name, self.session_ai)
        if not self.llm:
            return

        retriever = self._provider_backend.build_retriever(self.session_ai)

        def retrieve_and_format(input_dict):
            question = input_dict["input"]
            docs = retriever.get_relevant_documents(question)
            doc_context = "\n\n".join(escape_curlies(doc.page_content) for doc in docs)

            if self.session_ai.files:
                file_context = generate_file_blocks()
                context = f"{file_context}\n\n{doc_context}"
            else:
                context = doc_context

            self.session_ai.files_context = context
            return {
                "context": context,
                "history": input_dict.get("history", []),
                "input"  : question
            }

        self.conversation_chain = RunnableMap({
            "context": retrieve_and_format,
            "history": lambda input: input.get("history", []),
            "input"  : lambda input: input["input"]
        }) | self.prompt | self.llm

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

    def get_message_history(self, session_id: str) -> SQLChatMessageHistory:
        if not hasattr(self, "_history_cache"):
            self._history_cache = {}
        if session_id not in self._history_cache:
            self.logger.debug(f"Fetching message history for session: {session_id}")
            self._history_cache[session_id] = SQLChatMessageHistory(
                session_id=session_id,
                connection=DatabaseUtils.get_sqlalchemy_connection_string()
            )
        return self._history_cache[session_id]

    def clear_message_history(self, session_id: str):
        history = self.get_message_history(session_id)
        history.clear()
        self.logger.info(f"Cleared chat history for session {session_id}")
        # Reset file flag if needed

    def chat(self, content, session_id) -> AIMessage:
        self.logger.info(f"Processing chat for session {session_id}. Content: {content[:40]}...")

        result = self.chatbot.invoke(
            {"input": content},
            config={"configurable": {"session_id": session_id}}
        )

        # Push files to history if any (only once per session)
        if self.session_ai.files:
            session_history = self.get_message_history(session_id)
            session_history.add_user_message(HumanMessage(content=self.session_ai.files_context))

        self.logger.debug(f"Chat result: {result.content[:40]}...")
        return result

    def store_chat_metadata(self, ai_message: AIMessage) -> AIUsageMetadata:
        metadata = self._provider_backend.save_ai_metadata(ai_message, self.session_ai)
        return metadata

    def send_to_ai(self, content, session_ai: SessionAI):
        if self._provider_backend.is_chat_model(self.model_name):
            return self.chat(content, session_ai.session_id)
        elif self._provider_backend.is_image_generation(self.model_name) or self._provider_backend.is_emotion_detector(
                self.model_name):
            return self._provider_backend.send_raw_api_call(content, session_ai)
        return None

    def extract_result(self, result: AIMessage | Response):
        # TODO: store usage data from result.get('response_metadata')
        if isinstance(result, AIMessage):
            return self._provider_backend.extract_zulip_message(result)
        elif isinstance(result, Response):
            return self._provider_backend.extract_zulip_file(result)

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
