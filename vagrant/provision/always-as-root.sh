#!/usr/bin/env bash

source /app/vagrant/provision/common.sh

#== Provision script ==

info "Provision-script user: $(whoami)"

info "Restart web-stack"
service postgresql restart
hostnamectl set-hostname zumind.test
