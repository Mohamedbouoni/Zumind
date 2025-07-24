# Zulip AI Powered Bot

A commercial AI-powered bot for Zulip that supports multiple AI providers including OpenAI, OVHcloud, and others.

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Running the bot](#running-the-bot)
- [Deployment](#Docker setup)

## Development Environment Setup

### Prerequisites

Before setting up the development environment, ensure you have:

- **VirtualBox**: Virtualization environment.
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

Note: The script displays the PostgreSQL password after installation make sure you copy it to configure the .env.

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
DB_PASS=your db password (displayed when running the script )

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

# Debugging

## Setting Up Remote Debug Configuration

### Step 1: Configure Remote Interpreter

Ensure your PyCharm is configured with SSH interpreter:

1. **Host**: `127.0.0.1`
2. **Port**: `2222`
3. **Username**: `vagrant`
4. **Interpreter**: `/home/vagrant/.venv/bin/python`
5. **Sync folders**: Local project path ↔ `/app` (VM path)

### Step 2: Configure Django Settings for Remote Access

Before creating debug configurations, modify your Django settings to allow remote connections:

1. Open `zulipaibot/settings.py`
2. Find the `ALLOWED_HOSTS` setting and modify it to allow external connections:

```python

# change this line with :
# ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'zumind.test', '0.0.0.0']
```

3. Save the file

**Note**: This configuration is essential for remote debugging as PyCharm needs to connect to the Django server running
in the VM from your host machine.

### Step 3: Create Debug Configurations

Once you have the remote interpreter configured and Django settings updated, create debug configurations for the bot:

1. Go to: **Run → Edit Configurations...**
2. Click: **+** (Add New Configuration)
3. Select: **Python**

Create a run/debug configurations for the project:

#### Bot Process Configuration

- **Name**: `Zulip Bot (Remote)`
- **Script path**: `manage.py`
- **Parameters**: `runzulipbot`
- **Python interpreter**: Select your SSH interpreter
- **Working directory**: Your local project path
- **Environment variables**:
    - `PYTHONUNBUFFERED=1`
    - Add path to `.env` file if needed

## Steps to Debug

1. **Set breakpoints** by clicking in the left margin next to line numbers in your code
2. **Ensure file synchronization** between local and VM:
    - Go to **Tools → Deployment → Sync with Deployed**
    - Or right-click project → **Deployment → Download from vagrant@127.0.0.1:2222**
3. **Start debugging**:
    - Select your debug configuration from the dropdown
    - Click the debug button (🐛) or press `Shift+F9`
4. **Trigger the code path** to hit your breakpoints
5. **Use PyCharm's debugging features**:
    - Step through code (`F8` for step over, `F7` for step into)
    - Inspect variables in the debug console
    - Evaluate expressions


6. **Access Your Application**:

- Django Server: `http://zumind.test:8000`
- Admin Panel: `http://zumind.test:8000/admin`
- help page: `http://zumind.test:8000/help`

## Running the bot

Steps to do:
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

Update dependencies

```shell
pcu -u
```

```shell
python3 generate_headers
```

## Run dev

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