#!/usr/bin/env bash

set -e

ENV=${1:-dev}
PROJECT_NAME="aibotserver"

if ! command -v python3 >/dev/null 2>&1; then
    echo "❌ Python3 not found."
    exit 1
fi

if ! command -v pip3 >/dev/null 2>&1; then
    echo "❌ pip3 not found."
    exit 1
fi

if ! command -v virtualenv >/dev/null 2>&1; then
    echo "ℹ️  Installing virtualenv ..."
    pip3 install virtualenv
fi

echo "🔹 Creating virtual environment (.venv)"
python3 -m venv .venv
source .venv/bin/activate

echo "🔹 Upgrading pip"
pip install --upgrade pip

python -m pip install django

cd $PROJECT_NAME

echo "🔹 Installing requirements"
pip install -r requirements.txt

if [ "$ENV" = "dev" ]; then
    echo "🔹 Initializing Django project (dev mode)"
    if [ ! -d "$PROJECT_NAME" ]; then
        django-admin startproject $PROJECT_NAME .
    fi
    python manage.py migrate
    echo "🔹 Running dev server (CTRL+C to stop)"
    python manage.py runserver 0.0.0.0:8000
else
    echo "🔹 Running production setup"
    python manage.py migrate
    echo "✅ You should now configure your WSGI/ASGI server (gunicorn, uvicorn, etc.)"
fi

echo "✅ Environment ready!"
