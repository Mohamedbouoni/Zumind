import os
import sys
import logging
import re
from openai import OpenAI
import zulip
from dotenv import load_dotenv
from logging.handlers import RotatingFileHandler
import tiktoken
import sqlite3
import datetime


# Set up logging
LOGLEVEL = os.environ.get("LOGLEVEL", "INFO").upper()

# Configure logging
logging.basicConfig(level=LOGLEVEL)
logging.getLogger().setLevel(LOGLEVEL)  # Explicitly set the root logger's level

# Set up rotating log file
log_file = "zulip_chatgpt_bot.log"
log_handler = RotatingFileHandler(
    log_file, maxBytes=2 * 1024 * 1024, backupCount=3
)  # Rotate at 2MB per log file, keep 3 backups

# Set log format
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
log_handler.setFormatter(formatter)

# Optional: Add console logging for real-time monitoring
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

# Configure the root logger
logging.basicConfig(
    level=logging.DEBUG,
    handlers=[log_handler, console_handler],  # Log to both file and console
)

logging.info("Logging setup complete.")

# Load the .env file
load_dotenv()

logging.info(f"Loaded DEFAULT_MODEL_NAME: {os.environ.get('DEFAULT_MODEL_NAME')}")

if not os.path.exists("data"):
    os.makedirs("data")  # Fixed incorrect function name
if os.path.isfile("zulip_openai.db"):
    os.rename("zulip_openai.db", "data/zulip_openai.db")

# Use proper data folder for SQLite DB
# Use zulip_openai.db if present otherwise use data/zulip_openai.db
db_file = (
    "data/zulip_openai.db"
    if os.path.exists("data/zulip_openai.db")
    else "zulip_openai.db"
)
conn = sqlite3.connect(db_file)
cur = conn.cursor()

# Set up GPT-3 API key
client_openai = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Set up Zulip client
client = zulip.Client(config_file=".zuliprc")

PERMISSIONS_SET_CONTEXT = os.environ.get("PERMISSIONS_SET_CONTEXT", "admin")
DEFAULT_MODEL_NAME = os.environ.get("DEFAULT_MODEL_NAME", "gpt-4o")
BOT_NAME = os.environ.get("BOT_NAME", "RIA-GPT")
VERSION = "1.4.0"

# Load the prompt from the environment
# Load BOT_PROMPT from the environment or use a default value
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

NUM_BEFORE = int(os.environ.get("NUM_BEFORE", 50))

# Load whitelisted users from environment variable
WHITELISTED_USERS = os.environ.get("WHITELISTED_USERS", client.email)
whitelisted_users_set = set(WHITELISTED_USERS.split(","))
whitelisted_users_set.add(client.email)

contexts = {}


def is_user_whitelisted(email):
    """Check if the user's email is whitelisted."""
    return email in whitelisted_users_set


def add_to_whitelist(email):
    """Add an email to the whitelist."""
    whitelisted_users_set.add(email)
    logging.info(f"Added {email} to the whitelist.")


def remove_from_whitelist(email):
    """Remove an email from the whitelist."""
    if email in whitelisted_users_set:
        whitelisted_users_set.remove(email)
        logging.info(f"Removed {email} from the whitelist.")
    else:
        logging.warning(f"Email {email} not found in the whitelist.")


def num_tokens_from_messages(messages, model):
    """Returns the number of tokens used by a list of messages."""
    try:
        # Log the model being used for token calculation
        logging.info(f"Calculating tokens using model: {model}")

        # Get the encoding for the model
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        # Fall back to the default encoding if the model is not recognized
        logging.warning(f"Model '{model}' not recognized. Using fallback encoding.")
        encoding = tiktoken.get_encoding("cl100k_base")

    # Initialize token count
    num_tokens = 0

    if model.startswith("gpt-3") or model.startswith("gpt-4"):
        # Log the number of messages being processed
        logging.info(f"Number of messages being processed: {len(messages)}")

        for i, message in enumerate(messages):
            # Log each message's details
            logging.debug(
                f"Message {i + 1} [{message.get('role', 'unknown')}]: "
                f"Content length: {len(message.get('content', ''))} characters"
            )

            if "content" in message:
                num_tokens += 4  # Base cost for each message
                logging.debug(f"Base token cost (message {i + 1}): 4")

                for key, value in message.items():
                    encoded_length = len(encoding.encode(value))
                    num_tokens += encoded_length
                    logging.debug(
                        f"Token cost for key '{key}' in message {i + 1}: {encoded_length} tokens"
                    )
                    if key == "name":  # if there's a name, the role is omitted
                        num_tokens -= 1  # Adjust for role omission
                        logging.debug(
                            f"Adjusting token cost for 'name' in message {i + 1}: -1 token"
                        )

        # Add final reply priming cost
        num_tokens += 2
        logging.debug("Adding final priming cost for assistant reply: +2 tokens")

        # Log the total token count
        logging.info(f"Total token count: {num_tokens}")
        return num_tokens
    else:
        # Log if the model is not supported
        logging.error(
            f"Token calculation not implemented for model: {model}. Raising exception."
        )
        raise NotImplementedError(
            f"""num_tokens_from_messages() is not presently implemented for model {model}.
  See https://github.com/openai/openai-python/blob/main/chatml.md for information on how messages are converted to tokens."""
        )


def send_reply(reply, message):
    try:
        # Log the type of message being sent
        logging.info(f"Preparing to send a reply. Message type: {message['type']}")

        # Determine the response structure based on message type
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

        # Log the response content (truncate if necessary)
        content_preview = reply[:100] + "..." if len(reply) > 100 else reply
        logging.debug(f"Reply content (truncated if long): {content_preview}")

        # Send the message
        result = client.send_message(response)

        # Log the result of the send operation
        if result.get("result") != "success":
            logging.error(f"Failed to send message. Response: {result}")
        else:
            logging.info(f"Message sent successfully. Response: {result}")

    except KeyError as key_err:
        logging.error(f"Missing key in message: {key_err}")
    except Exception as e:
        logging.error("Error sending message:")
        logging.exception(e)  # Includes the stack trace for debugging


def get_gpt_response(messages, model=DEFAULT_MODEL_NAME):
    try:
        # Log the model and the number of messages being sent
        logging.info(f"Using GPT model: {model}")
        logging.info(f"Number of messages in the prompt: {len(messages)}")

        # Log the message contents (truncate for readability if needed)
        for i, message in enumerate(messages):
            content_preview = (
                message["content"][:100] + "..."
                if len(message["content"]) > 100
                else message["content"]
            )
            logging.debug(f"Message {i + 1} [{message['role']}]: {content_preview}")

        # Make the API call
        response = client_openai.chat.completions.create(
            messages=messages,
            model=model,
        )

        # Log response metadata
        logging.info("GPT response received successfully.")
        logging.debug(
            f"Response content: {response.choices[0].message.content.strip()}"
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        # Log detailed error information
        logging.error("Error during GPT response generation:")
        logging.exception(e)  # Includes stack trace
        return "OpenAI API error. Please try again later."


def print_help(msg):
    help_message = """# ChatGPT Assistant
This is a chatbot assistant that uses OpenAI's ChatGPT API to generate responses to your messages.

## How to use

To use the bot, simply mention it in a message, e.g. @**{bot}** hello!. The bot will then generate a response and send it back to you.
You can also write a private message to the bot without mentioning it.

## Subcommands

Subcommands are words starting with an exclamation mark, e.g. `!new`.
You can use the following subcommands to control the bot:

### General:
- `!help` - show this help message

### Context:
- `!topic` - use context from the current topic (default behaviour; subcommand not implemented/needed)
- `!stream` - use context from the current stream
- `!new` - start a new conversation; no previous context (the bot will use context from the previous conversation by default which may affect the generated response)
- `!contexts` - list all available contexts (e.g. `!cicada`, `!frankie`) and their values

### Model (default depends on server settings):
- `!gpt3` - use GPT-3.5 Turbo (4K tokens, up to 2.5K for input)
- `!gpt4` - use GPT-4 (8K tokens, up to 6K for input)
- `!gpt4o` - use GPT-4o (16K tokens, up to 8K for input)

### Global settings:
- `!set` - (not implemented yet) show current settings
- `!set context <name> <value>` - upsert a context like !cicada. Example: `!set context cicada Cicada is a business wallet`
- `!unset context <name>` - delete a context

### User settings (not implemented yet):
- `!me` - show your current settings
- `!me model gpt3` - set your default model to GPT-3.5 Turbo
- `!me model gpt4` - set your default model to GPT-4

## Example usage
- `@{bot} !gpt4 !stream Can you summarise previous messages?` - use GPT-4 and context from the current stream
- `@{bot} !new I have a question...` - start a new conversation using GPT-3.5 Turbo and no context (previous messages will be ignored)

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


def with_previous_messages(
    client, msg, messages, subcommands, token_limit, append_after_index, model
):
    # Add the prompt to the new_messages as the first system message
    new_messages = [{"role": "system", "content": BOT_PROMPT}] + messages.copy()

    # Load NUM_BEFORE from the environment
    NUM_BEFORE = int(os.environ.get("NUM_BEFORE", 50))

    if msg["type"] == "private":
        query = {
            "anchor": msg["id"],
            "num_before": NUM_BEFORE,  # Use the configured number of messages
            "num_after": 0,
            "apply_markdown": False,
            "include_anchor": False,
            "narrow": [{"operand": msg["sender_email"], "operator": "pm-with"}],
        }
    else:
        narrow = [
            {"operand": msg["display_recipient"], "operator": "stream"},
        ]

        # filter to topic by default
        if "stream" not in subcommands:
            narrow.append({"operand": msg["subject"], "operator": "topic"})

        query = {
            "anchor": msg["id"],
            "num_before": NUM_BEFORE,  # Use the configured number of messages
            "num_after": 0,
            "apply_markdown": False,
            "include_anchor": False,
            "narrow": narrow,
        }

    previous_messages = client.get_messages(query)["messages"]
    previous_messages.reverse()
    # Filter out unauthorized responses to avoid unnecessary context
    previous_messages = [
        msg
        for msg in previous_messages
        if "You are not authorized to use this bot." not in msg["content"]
    ]

    for msg in previous_messages:
        content = msg["content"].strip()

        # Remove mentions of the bot
        content = re.sub(r"@\*\*{bot}\*\*".format(bot=BOT_NAME), "", content)
        content = content.strip()

        # Get subcommands (words starting with exclamation mark)
        subcommands = get_subcommands(content)

        if client.email == msg["sender_email"]:
            role = "assistant"
        else:
            role = "user"

        new_messages.insert(
            append_after_index, {"role": role, "content": content.strip()}
        )
        tokens = num_tokens_from_messages(messages=new_messages, model=model)

        if tokens > token_limit:
            # Remove message from index 1
            new_messages = (
                new_messages[:append_after_index]
                + new_messages[append_after_index + 1 :]
            )
            break

    return new_messages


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


def process_set_subcommands(client, msg, messages, subcommands, content):
    content_chunks = content.strip().split()
    command = content_chunks[0].lower()
    if command == "context":
        if PERMISSIONS_SET_CONTEXT == "admin" and not is_admin(client, msg):
            send_reply("Sorry, only admins can un/set contexts", msg)
            return

        context_name = content_chunks[1].lower()

        disabled_contexts = [
            "topic",
            "stream",
            "new",
            "help",
            "contexts",
            "gpt3",
            "gpt4",
            "set",
            "unset",
            "me",
            "admin",
            "stats",
        ]
        if context_name in disabled_contexts:
            send_reply(f"Sorry, you can't set context for {context_name}", msg)
            return

        context_value = " ".join(content_chunks[2:])
        upsert_context(context_name, context_value)
        send_reply(f"I have set !{context_name} to: {context_value}", msg)


def process_unset_subcommands(client, msg, messages, subcommands, content):
    content_chunks = content.strip().split()
    command = content_chunks[0].lower()
    if command == "context":
        if PERMISSIONS_SET_CONTEXT == "admin" and not is_admin(client, msg):
            send_reply("Sorry, only admins can un/set contexts", msg)
            return

        context_name = content_chunks[1].lower()
        delete_context(context_name)
        send_reply(f"I have unset !{context_name}", msg)


def handle_message(event):
    global contexts, whitelisted_users_set
    global contexts

    logging.debug("Handling event type: {type}".format(type=event["type"]))

    if event["type"] != "message":
        return

    msg = event["message"]
    logging.debug(f"Message sender: {msg['sender_email']}")
    logging.debug(f"Message content: {msg['content']}")

    if event["type"] != "message":
        return

    msg = event["message"]
    content = msg["content"].strip()

    # Check if the sender is whitelisted
    if not is_user_whitelisted(msg["sender_email"]):
        logging.debug(f"User {msg['sender_email']} is not whitelisted.")
        if "not_allowed_warning_sent" not in msg or not msg["not_allowed_warning_sent"]:
            send_reply(
                "You are not authorized to use this bot. Please contact an administrator.",
                msg,
            )
            msg["not_allowed_warning_sent"] = True
        else:
            logging.debug(
                f"Rate limiting response to non-whitelisted user: {msg['sender_email']}"
            )
        return  # Prevent adding this message to further context accumulation

    if msg["sender_email"] == client.email:
        logging.debug("Ignoring message sent by myself")
        return

    if (
        msg["type"] != "private"
        and not re.search(r"@\*\*{bot}\*\*".format(bot=BOT_NAME), content)
        and not re.search(r"@{bot}".format(bot=BOT_NAME), content)
    ):
        logging.debug("Ignoring message not mentioning the bot or sent in private")
        return

    # get subcommands (words starting with exclamation mark)
    subcommands = get_subcommands(content)

    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logging.info(
        "%s Prompt from %s with subcommands: %s is: %s",
        str(current_time),
        str(msg["sender_email"]),
        ", ".join(subcommands),
        content,
    )

    # first get rid of the command or mention trigger
    content = re.sub(r"@\*\*{bot}\*\*".format(bot=BOT_NAME), "", content)
    content = re.sub("@{bot}".format(bot=BOT_NAME), "", content)
    content = content.strip()
    content = remove_subcommands(content, subcommands)

    if subcommands and "help" in subcommands:
        print_help(msg)
        return

    model_tokens = {
        # input limit for GPT-3.5 Turbo (context 4k, prompt 2.5k, response 1.5k)
        "gpt-3.5-turbo": 2500,
        "gpt-3.5-turbo-0301": 2500,
        # input limit for GPT-4 (context 8k, prompt 6k, response 2k)
        "gpt-4": 6000,
        "gpt-4o": 8000,
        "gpt-4-0314": 6000,
        "gpt-4-0613": 6000,
    }

    model = DEFAULT_MODEL_NAME or "gpt-3.5-turbo"

    if "gpt3" in subcommands:
        model = "gpt-3.5-turbo"
    elif "gpt4" in subcommands:
        model = "gpt-4"
    elif "gpt4o" in subcommands:
        model = "gpt-4o"
        model = "gpt-4"

    token_limit = model_tokens[model]

    messages = [
        {"role": "system", "content": os.environ["BOT_ROLE"]},
        {"role": "user", "content": f"{content}"},
    ]

    context_names = [context[0] for context in contexts]
    context_map = {context[0]: context[1] for context in contexts}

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
        process_set_subcommands(client, msg, messages, subcommands, content)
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
        process_unset_subcommands(client, msg, messages, subcommands, content)
        return

    append_after_index = 1

    for context_name in context_names:
        if context_name in subcommands:
            context_value = context_map[context_name]
            messages.insert(
                append_after_index, {"role": "system", "content": f"{context_value}"}
            )
            append_after_index += 1

    if not subcommands or "new" not in subcommands:
        if is_user_whitelisted(msg["sender_email"]):
            messages = with_previous_messages(
                client,
                msg,
                messages,
                subcommands,
                token_limit,
                append_after_index,
                model,
            )

    response = get_gpt_response(messages, model)
    send_reply(response, msg)


def main():
    global contexts
    logging.info("Initiate DB...")
    cur.execute(
        "CREATE TABLE IF NOT EXISTS contexts(name TEXT PRIMARY KEY, value TEXT)"
    )  # Add types to columns

    refetch_contexts()
    logging.info("Contexts")
    logging.info(contexts)

    result = client.get_profile()
    logging.debug(result)

    if result.get("code") == "UNAUTHORIZED":
        logging.error("Invalid API key")
        sys.exit(1)

    logging.info("Starting the GPT Zulip bot named: {bot}".format(bot=BOT_NAME))
    logging.debug("Bot email: {email}".format(email=client.email))
    client.call_on_each_event(handle_message, event_types=["message"])


if __name__ == "__main__":
    main()
