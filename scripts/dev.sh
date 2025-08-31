#!/bin/bash

set -e

echo "🔧 Iniciando ambiente de desenvolvimento..."

if [ ! -f .env ]; then
    echo "⚠️  Arquivo .env não encontrado. Execute ./scripts/setup.sh primeiro"
    exit 1
fi

echo "🗃️  Aplicando migrações mais recentes..."
alembic upgrade head

echo "🚀 Iniciando servidor de desenvolvimento..."
uvicorn main:app --host 0.0.0.0 --port 8000 --reload