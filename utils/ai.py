import os
from typing import Any
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories.sql import SQLChatMessageHistory
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OVHCloudEmbeddings
from langchain.chains import RetrievalQA

class BotAI:
    """
    Handles all AI/LangChain logic including RAG.
    """
    def __init__(self, db, model_name: str, api_key: str, model_url: str, bot_prompt: str):
        self.db = db
        self.llm = ChatMistralAI(
            model=model_name,
            api_key=api_key,
            endpoint=model_url,
            max_tokens=4096,
        )
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", bot_prompt + " The conversation history is {history}."),
            ("human", "{input}"),
        ])
        self.conversation_chain = self.prompt | self.llm
        self.chatbot = RunnableWithMessageHistory(
            self.conversation_chain,
            self.get_message_history,
            input_messages_key="input",
            history_messages_key="history"
        )
        self.enable_rag = bool(int(os.environ.get("ENABLE_RAG", "0")))
        self.rag_chain = None
        if self.enable_rag:
            self._setup_rag(api_key)

    def _setup_rag(self, api_key: str):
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

    def get_message_history(self, session_id: str):
        return SQLChatMessageHistory(
            session_id=session_id,
            connection_string=self.db.sqlite_url
        )

    def chat(self, content: str, session_id: str) -> Any:
        result = self.chatbot.invoke({"input": content}, config={"configurable": {"session_id": session_id}})
        return result

    def chat_rag(self, content: str) -> str:
        if not self.enable_rag or self.rag_chain is None:
            raise RuntimeError("RAG is not enabled or not properly configured.")
        rag_result = self.rag_chain.invoke({"query": content})
        return rag_result["result"]
