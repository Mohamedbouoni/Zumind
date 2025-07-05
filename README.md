# Zulip AI Powered Bot

A commercial AI-powered bot for Zulip that supports multiple AI providers including OpenAI, OVHcloud, and others to
come.

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Running the bot](#running-the-bot)
- [Running the bot in Docker container](#running-the-bot-in-docker-container)

## Development Environment Setup

### Prerequisites

Before setting up the development environment, ensure you have:

- **VirtualBox**: Virtualization environment.
- **Vagrant**: The development environment is provisioned with Vagrant
- **Dependencies**: Python 3.12 minimum, Git
- **API Requirements**:
    - AI Provider API Key (OVHcloud, OpenAI, etc.)
    - Zulip bot credentials

### Setting up Vagrant Environment

First, start and access the Vagrant virtual machine:

```shell
# Start the Vagrant VM
vagrant up

# SSH into the VM
vagrant ssh

# Navigate to the project directory (synced from host)
cd /app
```

Once inside the VM and in the `/app` directory, proceed with the setup steps below.

### Quick Start

For rapid development setup, use the automated initialization script:

```shell
# Run automated setup for development environment
./init_env.sh

# Copy the .env-example file and configure your environment
cp .env-example .env
cp .zuliprc-example .zuliprc
# Edit both files with your API keys and bot credentials
```

### Automated Environment Setup

The `init_env.sh` script provides complete environment configuration:

```shell
# Development environment (includes development dependencies)
./init_env.sh
```

**What the automated setup configures:**

- Python virtual environment (`.venv` directory)
- PostgreSQL 17 with dedicated database (`zulipaibot`) and user (`zulipai_user`)
- Redis server for caching and session management
- All required Python dependencies
- Database schema migrations

Note: The script displays the PostgreSQL password after installation make sure you copy it to configure the .env.

### Configuration Files

#### Environment Variables (`.env`)

Copy the `.env-example` file and configure:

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
2. Create a new Generic bot (recommended name: "Zumind")
3. Download the `.zuliprc` file or manually copy the credentials

### Development Workflow

#### Daily Development Setup

```shell
# Activate the virtual environment
source .venv/bin/activate

# Run the bot in development mode
python manage.py runzulipbot
```

## Running the bot

Steps to do:

1. Add Zulip Generic bot called `Zumind`, and download/update the `.zuliprc`
2. [Obtain AI Provider API key](https://platform.openai.com/account/api-keys)
3. Install `python3`, `pip` and `git`
4. (optional) Create virtual env

## TODO Add OVHcloud API key

```shell
python3 generate_headers
```

## Run dev

```shell
./tools/run-dev
```

4. You may also want to modify the bot role in `.env` which says:
   `"You are an internal chatbot assistant in a software development company."`

## Running the bot in Docker container (not tested)

```
docker build -t zumind .
cp .env-example .env
cp .zuliprc-example .zuliprc
docker-compose up -d
```

## TODO

Add PyCharm Instructions