#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
[ -e .env ] && { echo ".env already exists; not overwritten"; exit 0; }
umask 077
sed "s/^MONGO_ROOT_PASSWORD=$/MONGO_ROOT_PASSWORD=$(openssl rand -hex 24)/" .env.example > .env
echo "Created .env"
