import os
import sys
import logging
import zulip

def load_config(client):
    PERMISSIONS_SET_CONTEXT = os.environ.get("PERMISSIONS_SET_CONTEXT", "admin")
    BOT_NAME = os.environ.get("BOT_NAME", "RIA-GPT")
    VERSION = "2.0.0"

    # Whitelist logic
    WHITELISTED_USERS = os.environ.get("WHITELISTED_USERS", client.email)
    whitelisted_users_set = set(WHITELISTED_USERS.split(","))
    whitelisted_users_set.add(client.email)

    # --- 4. LLM & LangChain Setup (OVHcloud only) ---
    MODEL_NAME = os.environ.get("OVH_AI_ENDPOINTS_MODEL_NAME")
    API_KEY = os.environ.get("OVH_AI_ENDPOINTS_ACCESS_TOKEN")
    MODEL_URL = os.environ.get("OVH_AI_ENDPOINTS_MODEL_URL")
    BOT_PROMPT = os.environ.get(
        "BOT_PROMPT",
        "You are an assistant operating within the Zulip platform. Use formal British English. "
        "All responses must be Markdown formatted and include an empty line before the content for readability. "
        "When including code examples, ensure they are properly formatted for Markdown and compatible with Zulip, "
        "using triple backticks (```), the appropriate language identifier (e.g., php, python), and no leading whitespace to avoid rendering issues. "
        "RIADVICE is a BigBlueButton hosting provider. Tailor your responses to reflect RIADVICE's expertise in open-source solutions and technical topics. "
        "Keep your answers as short and concise as possible, focusing on clarity and avoiding lengthy explanations that do not add value. "
        "This helps save database storage and maintain efficient communication.",
    )

    return whitelisted_users_set, PERMISSIONS_SET_CONTEXT, BOT_NAME, MODEL_NAME, VERSION, API_KEY, MODEL_URL, BOT_PROMPT