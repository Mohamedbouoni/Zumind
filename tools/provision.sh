#!/bin/bash
set -e

# ===== Script metadata =====
SCRIPT=$(readlink -f "$0")
USER=$(whoami)
BASEDIR=$(dirname "$SCRIPT")
PROJECT_DIR="$BASEDIR/.."
ENV_FILE="$PROJECT_DIR/.env"
VENV_DIR="$PROJECT_DIR/.venv"
MANAGE_PY="$PROJECT_DIR/manage.py"
NOW=$(date +"%Y-%m-%d_%H.%M.%S")
DB_NAME="zulipaibot"
DB_USER="zulipai_user"
DB_PASS=$(openssl rand -base64 16)
REDIS_URL="redis://localhost:6379/0"
cd "$PROJECT_DIR"

# ===== Ensure we're in the right place =====
if [[ ! -f "$MANAGE_PY" ]]; then
    echo "❌ Error: manage.py not found in $PROJECT_DIR. Run this script from the project/tools directory."
    exit 1
fi

# ===== Install PostgreSQL if missing =====
if ! command -v psql &> /dev/null; then
    echo "Installing PostgreSQL..."
    sudo apt-get update
    sudo apt-get install -y postgresql postgresql-contrib
    sudo systemctl start postgresql
    sudo systemctl enable postgresql
else
    echo "PostgreSQL is already installed"
fi

# ===== Install Redis if missing =====
if ! command -v redis-server &> /dev/null; then
    echo "Installing Redis..."
    sudo apt-get install -y redis-server
    sudo systemctl start redis-server
    sudo systemctl enable redis-server
else
    echo "Redis is already installed"
fi

recreate_db() {
    # ===== Clean database and user =====
  echo "Cleaning old database and user if they exist..."
  sudo -u postgres psql <<EOF
DROP DATABASE $DB_NAME;
DROP ROLE $DB_USER;
EOF

  # ===== Create database and user =====
  echo "Creating PostgreSQL database and user..."
  sudo -u postgres psql <<EOF
CREATE DATABASE $DB_NAME;
CREATE USER $DB_USER WITH PASSWORD '$DB_PASS';
ALTER ROLE $DB_USER SET client_encoding TO 'utf8';
ALTER ROLE $DB_USER SET default_transaction_isolation TO 'read committed';
ALTER ROLE $DB_USER SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;
ALTER DATABASE $DB_NAME OWNER TO $DB_USER;
EOF

  echo "Updating .env file in $ENV_FILE..."
  update_env_var "DB_NAME" "$DB_NAME"
  update_env_var "DB_USER" "$DB_USER"
  update_env_var "DB_PASS" "$DB_PASS"
  update_env_var "REDIS_URL" "$REDIS_URL"

  # ===== Create Django superuser =====
  echo "Creating Django superuser..."
  echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('riadvice', 'contact@riadvice.tn', 'riadvice')" | python manage.py shell || true
}

# ===== Set up virtual environment if missing =====
if [[ ! -d "$VENV_DIR" ]]; then
    echo "Creating Python virtual environment..."
    python3 -m venv "$VENV_DIR"
fi
echo "Activating Python virtual environment..."
source "$VENV_DIR/bin/activate"

# ===== Install requirements =====
if [[ -f "$PROJECT_DIR/requirements-dev.txt" ]]; then
    echo "Installing requirements from requirements-dev.txt..."
    pip install --upgrade pip
    pip install -r "$PROJECT_DIR/requirements-dev.txt"
fi

# ===== .env file update/creation =====
update_env_var() {
    KEY="$1"
    VALUE="$2"
    if grep -q "^$KEY=" "$ENV_FILE" 2>/dev/null; then
        sed -i "s|^$KEY=.*|$KEY=$VALUE|" "$ENV_FILE"
    else
        echo "$KEY=$VALUE" >> "$ENV_FILE"
    fi
}

# ===== Run migrations =====
echo "Running Django migrations..."
cd "$PROJECT_DIR"
python manage.py makemigrations botserver || true
python manage.py makemigrations botscheduler || true
python manage.py migrate
python manage.py migrate django_celery_beat

# ===== Output credentials =====
echo "=============================================="
echo "Setup complete!"
echo "Project directory: $PROJECT_DIR"
echo "Virtual environment: $VENV_DIR"
echo "Database credentials:"
echo "  Name: $DB_NAME"
echo "  User: $DB_USER"
echo "  Password: $DB_PASS"
echo "Admin credentials:"
echo "  Username: riadvice"
echo "  Password: riadvice"
echo "=============================================="
echo "To activate virtual environment:"
echo " ↳ source $VENV_DIR/bin/activate"
echo "To start development server:"
echo " ↳ cd $PROJECT_DIR && python manage.py runserver"
echo "To start Celery worker:"
echo " ↳ cd $PROJECT_DIR && celery -A zulipaibot_project worker -l info -B"
