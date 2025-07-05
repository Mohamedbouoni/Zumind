# Zulip AI Powered Bot

An experimental AI-powered bot for Zulip that supports multiple AI providers including OpenAI, OVHcloud, and others.

## Table of Contents
- [Development Environment Setup](#development-environment-setup)
- [Running the bot](#running-the-bot)


## Development Environment Setup

### Prerequisites

Before setting up the development environment, ensure you have:
- **VirtualBox: Virtualization environment.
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
./init_env.sh dev

# Copy the .env-example file and configure your environment
cp .env-example .env
cp .zuliprc-example .zuliprc
# Edit both files with your API keys and bot credentials

# Activate the environment and run
source .venv/bin/activate
python manage runzulipaibot
```

### Automated Environment Setup

The `init_env.sh` script provides complete environment configuration:

```shell
# Development environment (includes development dependencies)
./init_env.sh dev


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


PyCharm IDE Configuration
Setting up PyCharm with Vagrant VM
To develop with PyCharm while executing code in the Vagrant VM:

Get SSH Connection Details:
shell
vagrant ssh-config
Note the Host, Port, and IdentityFile values.


Configure Remote Interpreter:

Open PyCharm Settings: File → Settings
Navigate to: Project:zumind → Python Interpreter
Click on the ... → Add interpreter
Select on SSH


SSH Configuration:
(details from vagrant ssh-config output )
Host: 127.0.0.1
Port: 2222
Username: vagrant
Authentication: Key pair
Private key file: Use the path from IdentityFile in ssh-config output
(typically: C:/Users/yourusername/.vagrant.d/insecure_private_keys/vagrant.key.ed25519)


Interpreter Path:

Remote interpreter: /app/.venv/bin/python (the virtual environment Python in the VM)
If unsure, run:  ssh -c "which python3"


Path Mappings:

Local path: Your project directory path
Remote path: /app

Deployment Configuration
Step 1: SSH Configuration Setup
Go to: Tools → Deployment → Configuration

1.Go to Connection Tab

2.Fill in the SSH details:

Type: SFTP
SSH configuration: Click the ... → SSH Configuration


3.In the SSH Configuration dialog:

Host: 127.0.0.1
Port: 2222
Username: vagrant
Authentication type: Key pair
Private key file: C:/Users/yourusername/.vagrant.d/insecure_private_keys/vagrant.key.ed25519
Test Connection to verify it works


Step 2: Deployment Configuration
After SSH is configured:

Root path: /app

Step 3: Mappings Configuration
Switch to the Mappings tab :

Local path:  path_to_your_project directory
Deployment path: /app



Step 4: Test the Configuration

Click "Test Connection" in the Connection tab
Apply and OK to save the configuration

Step 5: Enable Automatic Sync (Optional)
To automatically sync files when you save:

Go to: Tools → Deployment → Options
Enable: "Upload changed files automatically to the default server"
Set: "On explicit save action" or "Always"




## Running the bot

Steps to do:

1. Add Zulip Generic bot called `Zumind`, and download/update the `.zuliprc`
2. [Obtain AI Providers API key]
3. Install `python3`, `pip` and `git`
4. (optional) Create virtual env

<br>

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

## Run dev

```shell
./tools/run-dev
```

4. You may also want to modify the bot role in `.env` which says:
   `"You are an internal chatbot assistant in a software development company."`

