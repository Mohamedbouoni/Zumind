import os
import sys
import logging
import re
import zulip
from dotenv import load_dotenv
from utils.logging import setup_logging
from utils.config import load_config
from utils.db import *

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

setup_logging(log_file="zulip_ovhai_bot.log", env_var="LOGLEVEL", default_level="DEBUG")

logging.info("Logging setup complete.")

# --- 2. Data/DB folder setup ---
db_file, sqlite_url, conn, cur = setup_db()

# --- 3. Zulip Client ---
client = zulip.Client(config_file=".zuliprc")

whitelisted_users_set, PERMISSIONS_SET_CONTEXT, BOT_NAME, MODEL_NAME, VERSION, API_KEY, MODEL_URL, BOT_PROMPT = load_config(client)

contexts = {}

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
        upsert_context(context_name, context_value, conn, cur)
        send_reply(f"I have set !{context_name} to: {context_value}", msg)

def process_unset_subcommands(client, msg, subcommands, content):
    content_chunks = content.strip().split()
    command = content_chunks[0].lower()
    if command == "context":
        if PERMISSIONS_SET_CONTEXT == "admin" and not is_admin(client, msg):
            send_reply("Sorry, only admins can un/set contexts", msg)
            return
        context_name = content_chunks[1].lower()
        delete_context(context_name, conn, cur)
        send_reply(f"I have unset !{context_name}", msg)

def get_session_id(msg):
    # Per-user for PMs, per stream+topic for public
    if msg["type"] == "private":
        session_id = msg["sender_email"]
    else:
        session_id = f"{msg['display_recipient']}:{msg.get('subject', '')}"

    logging.info(f"[SESSION] Generated session_id: {session_id!r} from msg: {msg}")
    return session_id

def handle_message(event):
    logging.debug(f"Received event from Zulip: {event}")
    logging.info(f"Handling event type: {event['type']}")
    global contexts, whitelisted_users_set
    if event["type"] != "message":
        logging.debug(f"Ignoring event of type: {event["type"]}")
        return

    msg = event["message"]
    content = msg["content"].strip()
    logging.info(f"Raw incoming message: {content!r}")

    if msg["sender_email"] == client.email or msg["sender_email"] == "notification-bot@zulip.com":
        return

    if not is_user_whitelisted(msg["sender_email"]):
        send_reply(
            "You are not authorized to use this bot. Please contact an administrator.",
            msg,
        )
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

    refetch_contexts(cur)
    logging.info("Contexts loaded")
    logging.info(contexts)
    result = client.get_profile()
    logging.debug(result)
    if result.get("code") == "UNAUTHORIZED":
        logging.error("Invalid API key")
        sys.exit(1)
    logging.info("Starting the OVH AI Zulip bot named: {bot}".format(bot=BOT_NAME))
    logging.debug("Bot email: {email}".format(email=client.email))
    client.call_on_each_event(handle_message)

if __name__ == "__main__":
    main()
