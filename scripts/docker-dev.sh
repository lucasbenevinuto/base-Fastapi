#!/bin/bash

set -e

echo "🐳 Iniciando ambiente Docker para desenvolvimento..."

echo "🏗️  Construindo e iniciando containers..."
docker-compose up --build -d

echo "⏳ Aguardando containers ficarem prontos..."
sleep 10

echo "🗃️  Executando migrações no container..."
docker-compose exec app alembic upgrade head

echo "✅ Ambiente Docker pronto!"
echo "📱 API disponível em: http://localhost:8000"
echo "🗃️  PostgreSQL disponível em: localhost:5432"
echo ""
echo "📋 Comandos úteis:"
echo "   docker-compose logs app     # Ver logs da aplicação"
echo "   docker-compose logs db      # Ver logs do banco"
echo "   docker-compose down         # Parar containers"
echo "   docker-compose exec app bash # Acessar shell do container"