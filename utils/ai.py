import os
import importlib
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories.sql import SQLChatMessageHistory
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OVHCloudEmbeddings
from langchain.chains import RetrievalQA

PROVIDER_REGISTRY = {
    "openai": "utils.ai.openai.OpenAIBackend",
    "ovhcloud": "utils.ai.ovhcloud.OVHCloudBackend"
}

class BotAI:
    """
    Dynamic LLM backend supporting multiple providers/models, with RAG support.
    """
    def __init__(self, db, bot_prompt, default_provider="ovhcloud",
                 default_model_name=None, default_api_key=None):
        self.db = db
        self.bot_prompt = bot_prompt
        self.default_provider = default_provider
        self.default_model_name = default_model_name
        self.default_api_key = default_api_key
        self.provider = None
        self.model_name = None
        self.api_key = None
        self.llm = None
        self.prompt = None
        self.chatbot = None
        self._provider_backend = None

        # ---- RAG config ----
        self.enable_rag = bool(int(os.environ.get("ENABLE_RAG", "0")))
        self.rag_chain = None

        # At startup, set to defaults
        self.configure_provider(self.default_provider, self.default_model_name, self.default_api_key)

    def _load_provider_backend(self, provider_key):
        provider_path = PROVIDER_REGISTRY.get(provider_key)
        if not provider_path:
            raise ValueError(f"Unknown provider: {provider_key}")
        module_path, class_name = provider_path.rsplit('.', 1)
        module = importlib.import_module(module_path)
        backend_cls = getattr(module, class_name)
        return backend_cls

    def configure_provider(self, provider, model_name=None, api_key=None):
        """
        Switch provider and/or model.
        """
        backend_cls = self._load_provider_backend(provider)
        self._provider_backend = backend_cls(api_key or self.default_api_key)
        self.provider = provider
        self.model_name = model_name or self.default_model_name
        self.api_key = api_key or self.default_api_key
        self._build_llm()
        # (Re-)initialize RAG only if enabled and supported by this provider:
        if self.enable_rag and hasattr(self._provider_backend, "supports_rag") and self._provider_backend.supports_rag:
            self._setup_rag(self.api_key)
        else:
            self.rag_chain = None

    def configure_model(self, model_name):
        """
        Just update the model (provider is unchanged)
        """
        self.model_name = model_name
        self._build_llm()
        if self.enable_rag and hasattr(self._provider_backend, "supports_rag") and self._provider_backend.supports_rag:
            self._setup_rag(self.api_key)

    def _build_llm(self):
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", self.bot_prompt + " The conversation history is {history}."),
            ("human", "{input}"),
        ])
        self.llm = self._provider_backend.build_llm(self.model_name, self.prompt)
        self.conversation_chain = self.prompt | self.llm
        self.chatbot = RunnableWithMessageHistory(
            self.conversation_chain,
            self.get_message_history,
            input_messages_key="input",
            history_messages_key="history"
        )

    def _setup_rag(self, api_key):
        """
        Sets up RAG chain (currently only for OVHCloud/Mistral provider).
        """
        # This example assumes OVHCloud RAG (Mistral) and embeddings
        embeddings_endpoint = os.environ.get("OVH_EMBEDDINGS_ENDPOINT")
        embedding_model = OVHCloudEmbeddings(
            endpoint=embeddings_endpoint,
            api_key=api_key
        )
        vector_store = Chroma(persist_directory="db", embedding_function=embedding_model)
        retriever = vector_store.as_retriever()
        self.rag_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever
        )

    def get_message_history(self, session_id):
        return SQLChatMessageHistory(
            session_id=session_id,
            connection_string=self.db.sqlite_url
        )

    def chat(self, content, session_id):
        result = self.chatbot.invoke({"input": content}, config={"configurable": {"session_id": session_id}})
        return result

    def chat_rag(self, content):
        if not self.enable_rag or self.rag_chain is None:
            raise RuntimeError("RAG is not enabled or not properly configured.")
        rag_result = self.rag_chain.invoke({"query": content})
        return rag_result["result"]

    def list_providers(self):
        return list(PROVIDER_REGISTRY.keys())

    def list_models(self):
        return self._provider_backend.list_models()

    def get_model_info(self, model_name):
        return self._provider_backend.get_model_info(model_name)
