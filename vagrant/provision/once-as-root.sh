#!/usr/bin/env bash

source /app/vagrant/provision/common.sh

timezone=$(echo "$1")

info "Provision-script user: $(whoami)"

export DEBIAN_FRONTEND=noninteractive

info "Configure timezone"
timedatectl set-timezone ${timezone} --no-ask-password

info "Enable Percona PostgreSQL distribution"
sudo wget https://repo.percona.com/apt/percona-release_latest.$(lsb_release -sc)_all.deb
sudo dpkg -i percona-release_latest.$(lsb_release -sc)_all.deb
sudo rm percona-release_latest.$(lsb_release -sc)_all.deb

info "Update OS software"
sudo apt update
sudo apt upgrade -y

info "Install base developer tools"
sudo apt install -y wget curl git libmagic1 gnupg2 lsb-release zip unzip build-essential net-tools bash-completion jq

info "Install Redis for caching"
sudo apt install -y redis-server
sudo systemctl enable --now redis-server

info "Installing Percona PostgreSQL 17"
sudo percona-release setup ppg-17
sudo apt install -y percona-postgresql-17 \
  percona-postgresql-17-contrib \
  percona-postgresql-17-pgaudit \
  percona-postgresql-17-pgvector \
  percona-postgresql-17-wal2json

info "Configure PostgreSQL to listen for remote connections"
sudo sed -i "/^#*listen_addresses/c\listen_addresses = '*'" /etc/postgresql/17/main/postgresql.conf
sudo sed -i "$ a host all all all trust" /etc/postgresql/17/main/pg_hba.conf

info "Restarting PostgreSQL"
sudo systemctl restart postgresql

info "Initializing dev database and user"
sudo -u postgres psql -c "CREATE USER django_bot WITH PASSWORD 'django_bot';"
sudo -u postgres psql -c "CREATE DATABASE django_bot WITH OWNER 'django_bot';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE django_bot TO django_bot;"

sudo -u postgres psql -d zulipaibot -c "CREATE EXTENSION IF NOT EXISTS vector CASCADE;"

sudo -u postgres psql -c "CREATE USER zulipaibot_test WITH PASSWORD 'zulipaibot_test'"
sudo -u postgres psql -c "ALTER ROLE zulipaibot_test SUPERUSER;"
sudo -u postgres psql -d zulipaibot_test -c "CREATE EXTENSION IF NOT EXISTS vector CASCADE;"

