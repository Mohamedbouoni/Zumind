#!/bin/bash

# Define constants
APP_DIR="/opt/zulip-chatgpt-bot"
VENV_DIR="$APP_DIR/env"
SERVICE_NAME="zulip-chatgpt-bot"
PYTHON_VERSION="python3.12"

# Update package list and install required packages
sudo apt update
sudo apt install -y $PYTHON_VERSION-venv

# Set up Python virtual environment
cd $APP_DIR
$PYTHON_VERSION -m venv $VENV_DIR
source $VENV_DIR/bin/activate
pip install -r requirements.txt

deactivate

# Create systemd service file for the bot
SERVICE_FILE="/etc/systemd/system/$SERVICE_NAME.service"
sudo bash -c "cat > $SERVICE_FILE" <<EOL
[Unit]
Description=Zulip ChatGPT Bot Service
After=network.target

[Service]
Type=simple
WorkingDirectory=$APP_DIR
ExecStart=$VENV_DIR/bin/python3 $APP_DIR/main.py
Restart=always
User=$USER

[Install]
WantedBy=multi-user.target
EOL

# Reload systemd, enable and start the service
sudo systemctl daemon-reload
sudo systemctl enable $SERVICE_NAME
sudo systemctl start $SERVICE_NAME

echo "$SERVICE_NAME has been installed and started successfully."
