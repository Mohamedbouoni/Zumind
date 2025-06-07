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
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.chat_history import InMemoryChatMessageHistory
from dotenv import load_dotenv

load_dotenv()

_OVH_AI_ENDPOINTS_ACCESS_TOKEN = os.environ.get('OVH_AI_ENDPOINTS_ACCESS_TOKEN')
_OVH_AI_ENDPOINTS_MODEL_NAME = os.environ.get('OVH_AI_ENDPOINTS_MODEL_NAME')
_OVH_AI_ENDPOINTS_MODEL_URL = os.environ.get('OVH_AI_ENDPOINTS_MODEL_URL')

# Model config
model = ChatMistralAI(
    model=_OVH_AI_ENDPOINTS_MODEL_NAME,
    api_key=_OVH_AI_ENDPOINTS_ACCESS_TOKEN,
    endpoint=_OVH_AI_ENDPOINTS_MODEL_URL,
    max_tokens=1500
)

# Prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are Nestor, a helpful virtual assistant. The conversation history is {history}."),
    ("human", "{input}"),
])

# Chain: prompt | model
chain = prompt | model

# Memory function for session_id
def get_message_history(session_id: str):
    # In production, replace with persistent history (e.g. FileChatMessageHistory or DB)
    return InMemoryChatMessageHistory()

# Runnable with history (memory)
conversation = RunnableWithMessageHistory(
    chain,
    get_message_history,
    input_messages_key="input",
    history_messages_key="history"
)

# Simulate conversation (per user session)
session_id = "user-1"
inputs = [
    "Hello, my name is Ghazi.",
    "What is my name?",
    "What is your purpose?"
]
for question in inputs:
    print(f"\n👤: {question}")
    print("🤖:")
    result = conversation.invoke({"input": question}, config={"configurable": {"session_id": session_id}})
    output = result.content
    if "</think>" in output:
        output = output.split("</think>", 1)[-1].strip()
    print(output)
