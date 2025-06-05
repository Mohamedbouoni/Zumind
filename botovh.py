import os
import sys
import logging
import re
import zulip
from dotenv import load_dotenv
from logging.handlers import RotatingFileHandler
import sqlite3
import datetime

# LangChain & OVHcloud AI
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories.sql import SQLChatMessageHistory

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OVHCloudEmbeddings
from langchain.chains import RetrievalQA

# --- 1. ENV, Folders, Logging ---
load_dotenv()
LOGLEVEL = os.environ.get("LOGLEVEL", "INFO").upper()
log_file = "zulip_ovhai_bot.log"

# Set up rotating log file
log_handler = RotatingFileHandler(
    log_file, maxBytes=2 * 1024 * 1024, backupCount=3
)
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
log_handler.setFormatter(formatter)
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)

logging.basicConfig(
    level=getattr(logging, LOGLEVEL, logging.INFO),
    handlers=[log_handler, console_handler]
)
logging.info("Logging setup complete.")

# --- 2. Data/DB folder setup ---
if not os.path.exists("data"):
    os.makedirs("data")
if os.path.isfile("zulip_ovhai.db"):
    os.rename("zulip_ovhai.db", "data/zulip_ovhai.db")
db_file = "data/zulip_ovhai.db"
sqlite_url = f"sqlite:///{db_file}"
conn = sqlite3.connect(db_file)
cur = conn.cursor()

# --- 3. Zulip Client ---
client = zulip.Client(config_file=".zuliprc")

PERMISSIONS_SET_CONTEXT = os.environ.get("PERMISSIONS_SET_CONTEXT", "admin")
BOT_NAME = os.environ.get("BOT_NAME", "RIA-GPT")
VERSION = "2.0.0"

# Whitelist logic
WHITELISTED_USERS = os.environ.get("WHITELISTED_USERS", client.email)
whitelisted_users_set = set(WHITELISTED_USERS.split(","))
whitelisted_users_set.add(client.email)

contexts = {}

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

llm = ChatMistralAI(
    model=MODEL_NAME,
    api_key=API_KEY,
    endpoint=MODEL_URL,
    max_tokens=4096,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", BOT_PROMPT + " The conversation history is {history}."),
    ("human", "{input}"),
])

# --- Conversation memory dict (per session_id) ---
session_histories = {}
def get_message_history(session_id: str):
    return SQLChatMessageHistory(
        session_id=session_id,
        connection_string=sqlite_url
    )

conversation_chain = prompt | llm
chatbot = RunnableWithMessageHistory(
    conversation_chain,
    get_message_history,
    input_messages_key="input",
    history_messages_key="history"
)

# --- 5. Optional RAG Setup ---
ENABLE_RAG = bool(int(os.environ.get("ENABLE_RAG", "0")))
if ENABLE_RAG:
    EMBEDDINGS_ENDPOINT = os.environ.get("OVH_EMBEDDINGS_ENDPOINT")
    embedding_model = OVHCloudEmbeddings(
        endpoint=EMBEDDINGS_ENDPOINT,
        api_key=API_KEY
    )
    vector_store = Chroma(persist_directory="db", embedding_function=embedding_model)
    retriever = vector_store.as_retriever()
    rag_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever
    )

def is_user_whitelisted(email):
    return email in whitelisted_users_set

def add_to_whitelist(email):
    whitelisted_users_set.add(email)
    logging.info(f"Added {email} to the whitelist.")

def remove_from_whitelist(email):
    if email in whitelisted_users_set:
        whitelisted_users_set.remove(email)
        logging.info(f"Removed {email} from the whitelist.")
    else:
        logging.warning(f"Email {email} not found in the whitelist.")

def send_reply(reply, message):
    try:
        logging.info(f"Preparing to send a reply. Message type: {message['type']}")
        if message["type"] == "private":
            recipient_emails = [
                recipient["email"] for recipient in message["display_recipient"]
            ]
            response = {
                "type": "private",
                "to": recipient_emails,
                "content": reply,
            }
            logging.info(f"Sending private message to: {recipient_emails}")
        elif message["type"] == "stream":
            response = {
                "type": "stream",
                "to": message["display_recipient"],  # Stream name as a string
                "topic": message["subject"],  # Topic name
                "content": reply,
            }
            logging.info(
                f"Sending stream message to stream: '{message['display_recipient']}', topic: '{message['subject']}'"
            )
        else:
            logging.error(f"Unknown message type: {message['type']}")
            return

        content_preview = reply[:100] + "..." if len(reply) > 100 else reply
        logging.debug(f"Reply content (truncated if long): {content_preview}")
        result = client.send_message(response)
        if result.get("result") != "success":
            logging.error(f"Failed to send message. Response: {result}")
        else:
            logging.info(f"Message sent successfully. Response: {result}")
    except KeyError as key_err:
        logging.error(f"Missing key in message: {key_err}")
    except Exception as e:
        logging.error("Error sending message:")
        logging.exception(e)

def print_help(msg):
    help_message = """# Zulip AI Assistant
This is a chatbot assistant powered by OVHcloud AI using LangChain.

## How to use

To use the bot, simply mention it in a message, e.g. @**{bot}** hello!. The bot will then generate a response and send it back to you.
You can also write a private message to the bot without mentioning it.

## Subcommands
- `!help` - show this help message
- `!new` - start a new conversation (ignore previous context)
- `!contexts` - list all available contexts
- `!set context <name> <value>` - set a context
- `!unset context <name>` - unset a context
- `!whitelist add/remove <email>` - manage the whitelist (admin only)
- `!rag` - use RAG (Retrieval Augmented Generation, if enabled)
Bot version: {version}
""".format(
        bot=BOT_NAME, version=VERSION
    )
    send_reply(help_message, msg)

def get_subcommands(content):
    content_chunks = content.strip().split()
    subcommands = [
        word.lower().replace("!", "") for word in content_chunks if word.startswith("!")
    ]
    return subcommands

def remove_subcommands(content, subcommands):
    for subcommand in subcommands:
        content = re.sub(f"!{subcommand} ", "", content, flags=re.IGNORECASE).strip()
        content = re.sub(f"!{subcommand}", "", content, flags=re.IGNORECASE).strip()
    return content

def is_admin(client, msg):
    member = client.get_user_by_id(msg["sender_id"])
    return member.get("user", {}).get("is_admin")

def upsert_context(context_name, context_value):
    context_exists = cur.execute(
        "SELECT * FROM contexts WHERE name = ?", (context_name,)
    ).fetchone()
    if context_exists:
        cur.execute(
            "UPDATE contexts SET value = ? WHERE name = ?",
            (context_value, context_name),
        )
    else:
        cur.execute(
            "INSERT INTO contexts (name, value) VALUES (?, ?)",
            (context_name, context_value),
        )
    conn.commit()
    refetch_contexts()

def delete_context(context_name):
    cur.execute("DELETE FROM contexts WHERE name = ?", (context_name,))
    conn.commit()
    refetch_contexts()

def refetch_contexts():
    global contexts
    contexts = cur.execute("SELECT * FROM contexts").fetchall()

def process_set_subcommands(client, msg, subcommands, content):
    content_chunks = content.strip().split()
    command = content_chunks[0].lower()
    if command == "context":
        if PERMISSIONS_SET_CONTEXT == "admin" and not is_admin(client, msg):
            send_reply("Sorry, only admins can un/set contexts", msg)
            return

        context_name = content_chunks[1].lower()
        disabled_contexts = [
            "topic", "stream", "new", "help", "contexts", "set", "unset", "me", "admin", "stats",
        ]
        if context_name in disabled_contexts:
            send_reply(f"Sorry, you can't set context for {context_name}", msg)
            return

        context_value = " ".join(content_chunks[2:])
        upsert_context(context_name, context_value)
        send_reply(f"I have set !{context_name} to: {context_value}", msg)

def process_unset_subcommands(client, msg, subcommands, content):
    content_chunks = content.strip().split()
    command = content_chunks[0].lower()
    if command == "context":
        if PERMISSIONS_SET_CONTEXT == "admin" and not is_admin(client, msg):
            send_reply("Sorry, only admins can un/set contexts", msg)
            return
        context_name = content_chunks[1].lower()
        delete_context(context_name)
        send_reply(f"I have unset !{context_name}", msg)

def get_session_id(msg):
    # Per-user for PMs, per stream+topic for public
    if msg["type"] == "private":
        return msg["sender_email"]
    return f"{msg['display_recipient']}:{msg.get('subject', '')}"

def handle_message(event):
    logging.info(f"Handling event type: {event['type']}")
    global contexts, whitelisted_users_set
    if event["type"] != "message":
        return

    msg = event["message"]
    content = msg["content"].strip()
    logging.info(f"Raw incoming message: {content!r}")

    if not is_user_whitelisted(msg["sender_email"]):
        send_reply(
            "You are not authorized to use this bot. Please contact an administrator.",
            msg,
        )
        return

    if msg["sender_email"] == client.email:
        return

    if (
        msg["type"] != "private"
        and not re.search(r"@\*\*{bot}\*\*".format(bot=BOT_NAME), content)
        and not re.search(r"@{bot}".format(bot=BOT_NAME), content)
    ):
        return

    subcommands = get_subcommands(content)

    # Remove mention/trigger and subcommands from content
    content = re.sub(r"@\*\*{bot}\*\*".format(bot=BOT_NAME), "", content)
    content = re.sub("@{bot}".format(bot=BOT_NAME), "", content)
    content = content.strip()
    content = remove_subcommands(content, subcommands)

    if subcommands and "help" in subcommands:
        print_help(msg)
        return

    if "contexts" in subcommands:
        help_message = "Available contexts:\n"
        for context_name, context_value in contexts:
            help_message += f"- `!{context_name}`: {context_value}\n"
        send_reply(help_message, msg)
        return

    if "me" in subcommands:
        send_reply("This functionality is not implemented yet.", msg)
        return

    if "set" in subcommands:
        process_set_subcommands(client, msg, subcommands, content)
        return

    if "whitelist" in subcommands:
        content_chunks = content.strip().split()
        if len(content_chunks) < 3:
            send_reply(
                "Invalid whitelist command. Use '!whitelist add <email>' or '!whitelist remove <email>'",
                msg,
            )
            return
        action, email = content_chunks[1], content_chunks[2]
        if action == "add" and is_admin(client, msg):
            add_to_whitelist(email)
            send_reply(f"Added {email} to the whitelist.", msg)
        elif action == "remove" and is_admin(client, msg):
            remove_from_whitelist(email)
            send_reply(f"Removed {email} from the whitelist.", msg)
        else:
            send_reply("Invalid command or insufficient permissions.", msg)
        return

    if "unset" in subcommands:
        process_unset_subcommands(client, msg, subcommands, content)
        return

    # --- Context injection (contexts are handled as extra system messages) ---
    append_after_index = 1
    context_names = [context[0] for context in contexts]
    context_map = {context[0]: context[1] for context in contexts}
    messages = [{"role": "system", "content": BOT_PROMPT}, {"role": "user", "content": f"{content}"}]
    for context_name in context_names:
        if context_name in subcommands:
            context_value = context_map[context_name]
            messages.insert(append_after_index, {"role": "system", "content": f"{context_value}"})
            append_after_index += 1

    # --- Conversation/Session Memory & RAG Handling ---
    session_id = get_session_id(msg)
    memory = get_message_history(session_id)
    logging.debug(f"Session {session_id} current memory: {memory.messages}")

    try:
        if ENABLE_RAG or ("rag" in subcommands):
            logging.debug(f"RAG query: {content}")
            rag_result = rag_chain.invoke({"query": content})
            response = rag_result["result"]
            logging.debug(f"RAG raw result: {rag_result!r}")
        else:
            logging.debug(f"LangChain input (content): {content!r}")
            result = chatbot.invoke({"input": content}, config={"configurable": {"session_id": session_id}})
            response = result.content
            logging.debug(f"LangChain result raw object: {result!r}")

            # Token usage logging
            if hasattr(result, "response_metadata") and "token_usage" in result.response_metadata:
                usage = result.response_metadata["token_usage"]
                prompt_tokens = usage.get("prompt_tokens", "?")
                completion_tokens = usage.get("completion_tokens", "?")
                total_tokens = usage.get("total_tokens", "?")
                logging.info(f"TOKENS: Prompt: {prompt_tokens}, Completion: {completion_tokens}, Total: {total_tokens}")
            else:
                logging.info("No token usage information available.")

            if "</think>" in response:
                response = response.split("</think>", 1)[-1].strip()
    except Exception as e:
        logging.error(f"AI error: {e}", exc_info=True)
        response = "Sorry, there was a problem with the AI backend."

    send_reply(response, msg)

def main():
    global contexts
    logging.info("Initiate DB...")
    cur.execute(
        "CREATE TABLE IF NOT EXISTS contexts(name TEXT PRIMARY KEY, value TEXT)"
    )
    cur.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        session_id TEXT,
        message_index INTEGER,
        role TEXT,
        content TEXT,
        PRIMARY KEY (session_id, message_index)
    )
    """)

    refetch_contexts()
    logging.info("Contexts loaded")
    logging.info(contexts)
    result = client.get_profile()
    logging.debug(result)
    if result.get("code") == "UNAUTHORIZED":
        logging.error("Invalid API key")
        sys.exit(1)
    logging.info("Starting the OVH AI Zulip bot named: {bot}".format(bot=BOT_NAME))
    logging.debug("Bot email: {email}".format(email=client.email))
    client.call_on_each_event(handle_message, event_types=["message"])

if __name__ == "__main__":
    main()
