# Zulip AI Powered Bot

A commercial AI-powered bot for Zulip that supports multiple AI providers including OpenAI, OVHcloud, and others.

## Table of Contents
- [Development Environment Setup](#development-environment-setup)
- [Running the Bot](#running-the-bot)
- [Docker Setup](#docker-setup)

## Development Environment Setup

### Prerequisites

Before setting up the development environment, ensure you have:

- **VirtualBox**: Virtualization environment
- **Vagrant**: The development environment is provisioned with Vagrant
- **Dependencies**: Python 3.12 minimum, Git
- **API Requirements**:
  - AI Providers API Key (OVHcloud, OpenAI, etc.)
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
# Clone the repository
git clone https://gitea.riadvice.net/RIADVICE/zumind
cd zumind

# Make the initialization script executable
chmod +x init_env.sh

# Run automated setup for development environment
./init_env.sh

# Copy the .env-example file and configure your environment
cp .env-example .env
cp .zuliprc-example .zuliprc
# Edit both files with your API keys and bot credentials

python manage.py runzulipaibot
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

Note: The script displays the PostgreSQL password after installation. Make sure you copy it to configure the .env file.

### Configuration Files

#### Environment Variables (`.env`)

Copy the `.env-example` file and configure:

```env
# Required Configuration
OPENAI_API_KEY=your_openai_api_key_here
OVH_AI_ACCESS_TOKEN=your_ovh_api_key_here
# Database
DB_NAME=zulipaibot
DB_USER=zulipai_user
DB_PASS=your_db_password_displayed_when_running_the_script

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


### PyCharm IDE Configuration

#### Setting up PyCharm with Vagrant VM

To develop with PyCharm while executing code in the Vagrant VM:

**Get SSH Connection Details:**

```shell
vagrant ssh-config
```

Note the Host, Port, and IdentityFile values.

**Configure Remote Interpreter:**

1. Open PyCharm Settings: File → Settings
2. Navigate to: Project:zumind → Python Interpreter
3. Click on the ... → Add interpreter
4. Select on SSH

**SSH Configuration:**

(Details from vagrant ssh-config output)

- Host: 127.0.0.1
- Port: 2222
- Username: vagrant
- Authentication: Key pair
- Private key file: Use the path from IdentityFile in ssh-config output (typically: `C:/Users/yourusername/.vagrant.d/insecure_private_keys/vagrant.key.ed25519`)

**Interpreter Path:**

- Remote interpreter: `/app/.venv/bin/python` (the virtual environment Python in the VM)
- If unsure, run: `ssh -c "which python3"`

**Path Mappings:**

- Local path: Your project directory path
- Remote path: `/app`

### Debugging

#### Setting Up Debug Configuration

Once you have the remote interpreter configured, create a debug configuration for the bot:

1. Go to: Run → Edit Configurations...
2. Click: + (Add New Configuration)
3. Select: Python

Create two run/debug configurations for the project:
1. Django Server Configuration

- Name: manage runserver
- Script: manage.py
- Parameters: runserver
- Working Directory: /app
- Environment: PYTHONUNBUFFERED=1

**2. Bot Process Configuration**

- Name: manage runzulipbot
- Script: manage.py
- Parameters: runzulipbot
- Working Directory: /app
- Environment: PYTHONUNBUFFERED=1

#### Compound Configuration

Create a compound configuration called ZulipAIBot that includes both configurations:

1. Go to Run/Debug Configurations
2. Click the + button and select Compound
3. Name it ZulipAIBot
4. Add both manage runserver and manage runzulipbot configurations

#### Debugging Workflow

- **Individual debugging:** Select either configuration and click the debug button
- **Full system debugging:** Select ZulipAIBot compound configuration to debug both services simultaneously

**Steps to debug:**

1. Set breakpoints by clicking in the left margin next to line numbers in your code
2. Start debugging:
   - Select your ZulipAIBot Debug configuration from the dropdown
   - Click the debug button (🐛) or press Shift+F9

## Running the Bot

### Steps to do:

1. Add Zulip Generic bot called `Zumind`, and download/update the `.zuliprc`
2. Obtain AI Providers API key
3. Install `python3`, `pip` and `git`
4. (Optional) Create virtual env

```shell
git clone https://gitea.riadvice.net/RIADVICE/zumind
cd zumind

cp .env-example .env
nano .env # fill your API keys

cp .zuliprc-example .zuliprc
nano .zuliprc # replace with your config

python3 -m venv env # optional
source env/bin/activate # optional

pip install -r requirements.txt
```

```shell
python3 generate_headers
```

### Run Development Environment

```shell
./tools/run-dev
```

You may also want to modify the bot role in `.env` which says: `"You are an internal chatbot assistant in a software development company."`

## Testing

Run the test suite to verify your setup and ensure code quality:

```shell
# Run all tests
python manage.py test --settings=zulipaibot.test_settings

# Run specific test modules
python manage.py test botserver.tests.test_ruleset_mention --settings=zulipaibot.test_settings
python manage.py test botserver.tests.test_ruleset_response --settings=zulipaibot.test_settings
python manage.py test botserver.tests.test_ruleset_code_blocks --settings=zulipaibot.test_settings

# Run specific test classes
python manage.py test botserver.tests.test_ruleset_mention.RulesetIsBotMentionedTests --settings=zulipaibot.test_settings
python manage.py test botserver.tests.test_ruleset_code_blocks.RulesetRemoveCodeBlocksTests --settings=zulipaibot.test_settings
```

## Docker Setup

**TODO**: Complete Docker setup documentation

```shell
docker build -t zumind .
cp .env-example .env
cp .zuliprc-example .zuliprc
docker-compose up -d
```