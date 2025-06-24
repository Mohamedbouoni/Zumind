#!/usr/bin/env bash

set -e

ENV=${1:-dev}

# Configuration variables
DB_NAME="zulipaibot"
DB_USER="zulipai_user"
VENV_DIR=".venv"
DB_PASS=""

echo "🔹 Checking Python environment"

if ! command -v python3 >/dev/null 2>&1; then
    echo "❌ Python3 not found."
    exit 1
fi

if ! command -v pip3 >/dev/null 2>&1; then
    echo "❌ pip3 not found."
    exit 1
fi

if ! command -v virtualenv >/dev/null 2>&1; then
    echo "ℹ️ Installing virtualenv ..."
    pip3 install virtualenv
fi

# Get UBUNTU_CODENAME from /etc/os-release
UBUNTU_CODENAME=$(grep UBUNTU_CODENAME /etc/os-release | cut -d= -f2)

echo "🔹 Checking for Percona PostgreSQL installation"

if ! command -v psql >/dev/null 2>&1; then
    echo "🔹 Installing Percona PostgreSQL..."

    wget https://repo.percona.com/apt/percona-release_latest."$UBUNTU_CODENAME"_all.deb
    sudo dpkg -i percona-release_latest."$UBUNTU_CODENAME"_all.deb
    rm percona-release_latest."$UBUNTU_CODENAME"_all.deb

    sudo percona-release setup ppg-17
    sudo apt-get update
    sudo apt-get install -y \
        percona-postgresql-17 \
        percona-postgresql-17-repack \
        percona-postgresql-17-pgaudit \
        percona-pg-stat-monitor17 \
        percona-pgaudit17-set-user \
        percona-pgbadger \
        percona-postgresql-17-wal2json \
        percona-postgresql-contrib
else
    echo "✅ PostgreSQL already installed"
fi

echo "🔹 Checking Redis installation"

if ! command -v redis-server >/dev/null 2>&1; then
    echo "🔹 Installing Redis..."
    sudo apt-get install -y redis-server
    sudo systemctl enable --now redis-server
else
    echo "✅ Redis already installed"
fi

# Create database and user if not exists
echo "🔹 Verifying PostgreSQL database and user..."
DB_EXIST=$(sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname = '$DB_NAME'")
USER_EXIST=$(sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname = '$DB_USER'")

if [[ "$USER_EXIST" != "1" ]]; then
    echo "🔹 Creating PostgreSQL user $DB_USER"
    DB_PASS=$(openssl rand -base64 16)
    sudo -u postgres psql -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASS';"
    sudo -u postgres psql -c "ALTER ROLE $DB_USER SET client_encoding TO 'utf8';"
    sudo -u postgres psql -c "ALTER ROLE $DB_USER SET default_transaction_isolation TO 'read committed';"
    sudo -u postgres psql -c "ALTER ROLE $DB_USER SET timezone TO 'UTC';"
else
    echo "✅ PostgreSQL user $DB_USER already exists"
    DB_PASS="(already set – not regenerated)"
fi

if [[ "$DB_EXIST" != "1" ]]; then
    echo "🔹 Creating PostgreSQL database $DB_NAME"
    sudo -u postgres psql -c "CREATE DATABASE $DB_NAME OWNER $DB_USER;"
    sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;"
else
    echo "✅ Database $DB_NAME already exists"
fi

# Python environment setup
echo "🔹 Creating virtual environment ($VENV_DIR)"
python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

echo "🔹 Upgrading pip"
pip install --upgrade pip

echo "🔹 Installing requirements"
pip install -r requirements.txt

if [ "$ENV" = "dev" ]; then
    echo "🔹 Installing dev requirements"
    pip install -r requirements-dev.txt
    echo "🔹 Running initial migrations"
    python manage.py migrate
else
    echo "🔹 Running production setup"
    python manage.py migrate
    echo "✅ You should now configure your WSGI/ASGI server (gunicorn, uvicorn, etc.)"
fi

echo
echo "🎉 Setup complete!"
echo "📦 Database Name : $DB_NAME"
echo "👤 Database User : $DB_USER"
echo "🔐 Database Pass : $DB_PASS"
echo "📂 Virtual Env   : $VENV_DIR"
echo
echo "👉 Activate the virtual environment:"
echo "   source $VENV_DIR/bin/activate"
