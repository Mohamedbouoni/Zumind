# Zulip AI Powered Bot

Mostly ChatGPT generated experimental bot. You can read a related blog article.

## Table of Contents
- [How to use the bot](#how-to-use-the-bot)
- [Development Environment Setup](#development-environment-setup)
- [Running the bot](#running-the-bot)
- [Running the bot in Docker container](#running-the-bot-in-docker-container)

## How to use the bot

As it's a Chat bot style, it works in a conversation. This context may affect future questions, so if you want to start
new conversation, you can use this:

## Help

Write !help to a bot / mention him, to print this message:

```
# ChatGPT Assistant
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

Example custom defined context: `!cicada` - add system context for Cicada; this may provide more accurate responses

### Model:
- `!gpt3` - use GPT-3.5 Turbo (default; 4K tokens, up to 2.5K for input)
- `!gpt4` - use GPT-4 (8K tokens, up to 6K for input)

### Global settings (admins only):
- `!set` - (not implemented yet) show current settings
- `!set context <name> <value> - upsert a context like !cicada. Example: `!set context cicada Cicada is a business wallet`
- `!unset context <name>` - delete a context

### User settings (not implemented yet):
- `!me` - show your current settings
- `!me model gpt3` - set your default model to GPT-3.5 Turbo
- `!me model gpt4` - set your default model to GPT-4

## Example usage
- `@{bot} !gpt4 !stream Can you summarise previous messages?` - use GPT-4 and context from the current stream
- `@{bot} !new I have a question...` - start a new conversation using GPT-3.5 Turbo and no context (previous messages will be ignored)

Bot version: {version}
```

### New conversation

To start a new conversation (as it fetches the history for up to 6K tokens, depends on the model and settings) just
write `!new` subcommand anywhere in the message.

#### Examples

```
Message: new My name is XY.
Message: @GPT new My name is XY.
Message: @GPT new New day is coming. How are you?
```

### Generally + Private message

You can simply write a direct message to the bot, and he will answer your prompt.

#### Examples

```
# Conversation; all possible messages until the token `new` are sent in the conversation
Message: new My name is XY.
GPT: ...
Message: What is my name?

# Single prompt; only the current prompt is being sent
Message: new My name is XY.
GPT: ...
Message: new What is my name?
```

### Public + private streams

You will need to active the bot by mentioning him, like `@GPT`

Those activations are then being replaced in the prompt.

To start a new conversation, you can do the same thing like in private messages.

For private streams

> Warning: I have not fully tested it with private streams yet, but there may be problems if the stream's history is
> Protected and bot is added as a subscriber there.

#### Examples

```
# Conversation; e.g. with previous messages
Message: @GPT !new My name is XY.
GPT: ...
Message: @GPT What is my name?

# Single prompt; only the current prompt is being sent without previous context
Message: My name is XY. @GPT
GPT: ...
# as the !new subcommand is used, GPT will not know your name
Message: @GPT !new What is my name?
```

## Development Environment Setup

### Prerequisites

Before setting up the development environment, ensure you have:

- **Operating System**: Ubuntu with sudo access
- **Dependencies**: Python 3.6+, Git
- **API Requirements**:
  - OpenAI API key
  - Zulip bot credentials

### Quick Start

For rapid development setup, use the automated initialization script:

```shell
# Clone the repository
git clone https://github.com/parallelo3301/zulip-chatgpt-bot
cd zulip-chatgpt-bot

# Make the initialization script executable
chmod +x init_env.sh

# Run automated setup for development environment
./init_env.sh dev

# Configure your environment
cp .env-example .env
cp .zuliprc-example .zuliprc
# Edit both files with your API keys and bot credentials

# Activate the environment and run
source .venv/bin/activate
./tools/run-dev
```

### Automated Environment Setup

The `init_env.sh` script provides complete environment configuration:

```shell
# Development environment (includes development dependencies)
./init_env.sh dev

# Production environment (minimal dependencies only)
./init_env.sh prod
```

**What the automated setup configures:**
- Python virtual environment (`.venv` directory)
- PostgreSQL 17 with dedicated database (`zulipaibot`) and user (`zulipai_user`)
- Redis server for caching and session management
- All required Python dependencies
- Database schema migrations

### Manual Setup (Alternative Method)

If you prefer manual configuration or the automated script encounters issues:

#### 1. Create Python Virtual Environment
```shell
python3 -m venv .venv
source .venv/bin/activate
```

#### 2. Install Python Dependencies
```shell
# Core dependencies
pip install -r requirements.txt

# Development dependencies (for development environment only)
pip install -r requirements-dev.txt
```

#### 3. Setup System Services (Ubuntu)
```shell
# Update package list and install required services
sudo apt update
sudo apt install postgresql redis-server

# Enable services to start on boot
sudo systemctl enable postgresql redis-server

# Start services immediately
sudo systemctl start postgresql redis-server
```

#### 4. Configure Database
```shell
# Create database and user
sudo -u postgres createdb zulipaibot
sudo -u postgres createuser zulipai_user
sudo -u postgres psql -c "ALTER USER zulipai_user CREATEDB;"
```

#### 5. Run Database Migrations
```shell
python manage.py migrate
```

### Configuration Files

#### Environment Variables (`.env`)

Create your `.env` file from the template and configure:

```env
# Required Configuration
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql://zulipai_user:password@localhost/zulipaibot
REDIS_URL=redis://localhost:6379/0

# Optional Configuration
BOT_ROLE=You are an internal chatbot assistant in a software development company.
DEBUG=True
```

#### Zulip Bot Credentials (`.zuliprc`)

Configure your Zulip bot credentials:

```ini
[api]
email=your-bot@your-zulip-domain.com
key=your_bot_api_key
site=https://your-zulip-domain.com
```

**To obtain bot credentials:**
1. Navigate to your Zulip organization settings
2. Create a new Generic bot (recommended name: "GPT")
3. Download the `.zuliprc` file or manually copy the credentials

### Development Workflow

#### Daily Development Setup
```shell
# Activate the virtual environment
source .venv/bin/activate

# Start required services (if not already running)
sudo systemctl start postgresql redis-server

# Run the bot in development mode
./tools/run-dev
```

### Troubleshooting Development Environment

#### Common Setup Issues

**Bot doesn't respond to messages:**
```shell
# Verify bot credentials
cat .zuliprc

# Check API key configuration
grep OPENAI_API_KEY .env

# Test bot connection
./tools/run-dev
```

**Database connection errors:**
```shell
# Check PostgreSQL service status
sudo systemctl status postgresql

# Reset database if needed
sudo -u postgres dropdb zulipaibot
sudo -u postgres createdb zulipaibot
python manage.py migrate
```

**Redis connection issues:**
```shell
# Check Redis service status
sudo systemctl status redis-server

# Test Redis connectivity
redis-cli ping  # Should return "PONG"
```

**File permission errors:**
```shell
# Fix ownership of project files
sudo chown -R $USER:$USER .

# Make scripts executable
chmod +x init_env.sh tools/run-dev
```

#### Environment Verification Commands

```shell
# Verify all system services are running
sudo systemctl status postgresql redis-server

# Test Python environment setup
source .venv/bin/activate
python -c "import openai, redis, psycopg2; print('All modules loaded successfully')"

# Test database connectivity
python manage.py dbshell
```

### Security Considerations for Development

- **API Key Protection**: Never commit `.env` or `.zuliprc` files to version control
- **File Permissions**: Set restrictive permissions on configuration files:
  ```shell
  chmod 600 .env .zuliprc
  ```
- **Database Security**: The setup script generates secure random passwords automatically
- **Environment Isolation**: Always use virtual environments to avoid dependency conflicts

## Running the bot

Steps to do:

1. Add Zulip Generic bot called `GPT`, and download/update the `.zuliprc`
2. [Obtain OpenAI API key](https://platform.openai.com/account/api-keys)
3. Install `python3`, `pip` and `git`
4. (optional) Create virtual env

<br>

```shell
git clone https://github.com/parallelo3301/zulip-chatgpt-bot
cd zulip-chatgpt-bot

cp .env-example .env
nano .env # fill OPENAI_API_KEY

cp .zuliprc-example .zuliprc
nano .zuliprc # replace with your config

python3 -m venv env # optional
source env/bin/activate # optional

pip install -r requirements.txt
```

```shell
python3 generate_headers
```

## Run dev

```shell
./tools/run-dev
```

4. You may also want to modify the bot role in `.env` which says:
   `"You are an internal chatbot assistant in a software development company."`

## Running the bot in Docker container

```
docker build -t zulip-chatgpt-bot .
docker-compose up -d 
```

