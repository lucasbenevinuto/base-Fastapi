#!/bin/bash

set -e

if [ -z "$1" ]; then
    echo "❌ É necessário fornecer uma mensagem para a migração"
    echo "Uso: ./scripts/migrate.sh \"mensagem da migração\""
    exit 1
fi

echo "🗃️  Criando nova migração: $1"
alembic revision --autogenerate -m "$1"

echo "🚀 Aplicando migração..."
alembic upgrade head

echo "✅ Migração concluída com sucesso!"