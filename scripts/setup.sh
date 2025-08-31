#!/bin/bash

set -e

echo "🚀 Configurando ambiente do projeto..."

echo "📦 Instalando dependências..."
pip install -r requirements.txt

echo "🔧 Verificando arquivo .env..."
if [ ! -f .env ]; then
    echo "📄 Criando arquivo .env a partir do .env.example..."
    cp .env.example .env
    echo "⚠️  Configure suas variáveis de ambiente no arquivo .env"
else
    echo "✅ Arquivo .env já existe"
fi

echo "🗃️  Executando migrações do banco de dados..."
alembic upgrade head

echo "✅ Setup concluído com sucesso!"
echo "🏃 Para executar o projeto:"
echo "   python main.py"
echo "   ou"
echo "   docker-compose up --build"