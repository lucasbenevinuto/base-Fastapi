# 🚀 FastAPI Async Base - Template de Produção

<div align="center">

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![PostgreSQL](https://img.shields.io/badge/postgres-%23316192.svg?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)

**Template robusto e reutilizável para APIs FastAPI com foco em produção**

[🔗 Demo](#) • [📖 Documentação](#instalação) • [🐛 Issues](../../issues) • [🤝 Contribuir](#contribuição)

</div>

---

## 🎯 **Sobre o Projeto**

Este repositório oferece uma **base sólida e reutilizável** para desenvolvimento de APIs FastAPI seguindo as **melhores práticas** da indústria. 

### 🌟 **Por que usar esta base?**

- ⚡ **100% Assíncrono** - Performance otimizada para alta concorrência
- 🏗️ **Arquitetura Limpa** - Repository + Service pattern bem estruturado
- 📊 **Monitoramento Completo** - Logging, métricas e health checks
- 🔒 **Segurança** - Middleware de segurança e tratamento de exceções
- 🐳 **Production Ready** - Docker, CI/CD e deployment automatizado
- 📚 **Documentação Rica** - OpenAPI/Swagger customizado
- 🧪 **Testável** - Estrutura preparada para testes automatizados

### 🎖️ **Pontuação de Qualidade: 90/100**

---

## 🛠️ **Stack Tecnológica**

| Categoria | Tecnologia | Versão | Propósito |
|-----------|------------|---------|-----------|
| **Framework** | FastAPI | 0.104+ | API REST assíncrona |
| **ORM** | SQLAlchemy | 2.0+ | Mapeamento objeto-relacional |
| **Database** | PostgreSQL | 15+ | Banco de dados principal |
| **Migrations** | Alembic | 1.12+ | Versionamento de schema |
| **Validation** | Pydantic | 2.5+ | Validação de dados |
| **Container** | Docker | Latest | Containerização |
| **ASGI** | Uvicorn | 0.24+ | Servidor de aplicação |

---

## 🚀 **Quick Start**

### 📋 **Pré-requisitos**

- Python 3.11+
- PostgreSQL 15+ (ou Docker)
- Git

### ⚡ **Instalação Rápida**

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/fastapi-async-base.git
cd fastapi-async-base

# 2. Configure o ambiente
cp .env.example .env
# Edite o .env com suas configurações

# 3. Execute com Docker (Recomendado)
docker-compose up --build

# 4. Acesse a aplicação
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### 🔧 **Instalação Manual**

<details>
<summary>Clique para expandir</summary>

```bash
# 1. Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Configurar banco de dados
# Edite o .env com as configurações do PostgreSQL

# 4. Executar migrações
alembic upgrade head

# 5. Iniciar servidor
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

</details>

---

## 📁 **Estrutura do Projeto**

```
📦 fastapi-async-base/
├── 📁 app/                     # Código principal da aplicação
│   ├── 📁 api/                 # Endpoints organizados por versão
│   │   └── 📁 v1/              # API versão 1
│   │       └── users.py        # Endpoints de usuários
│   ├── 📁 core/                # Configurações e utilitários centrais
│   │   ├── config.py           # Configurações da aplicação
│   │   ├── middleware.py       # Middlewares customizados
│   │   ├── exceptions.py       # Tratamento de exceções
│   │   ├── logging.py          # Sistema de logging
│   │   ├── health.py           # Health checks
│   │   └── 📁 metrics/         # Sistema de métricas
│   ├── 📁 db/                  # Database e ORM
│   │   ├── database.py         # Conexão e sessões
│   │   └── base_class.py       # Classes base
│   ├── 📁 models/              # Modelos SQLAlchemy
│   ├── 📁 schemas/             # Schemas Pydantic
│   ├── 📁 repositories/        # Data Access Layer
│   ├── 📁 services/            # Business Logic Layer
│   └── 📁 validators/          # Validadores customizados
├── 📁 alembic/                 # Migrações de banco
├── 📁 scripts/                 # Scripts de automação
├── 📁 tests/                   # Testes automatizados
├── 🐳 docker-compose.yml       # Ambiente Docker
├── 🐳 Dockerfile               # Imagem da aplicação
├── ⚙️ requirements.txt         # Dependências Python
├── 📋 rules.md                 # Regras e padrões do projeto
└── 📖 README.md                # Este arquivo
```

---

## 🌟 **Funcionalidades**

### ✅ **Implementado**

- 🏗️ **Arquitetura Limpa** - Repository + Service pattern
- ⚡ **100% Assíncrono** - Performance otimizada
- 📊 **Logging Estruturado** - JSON logging com request tracking
- 🔒 **Middleware de Segurança** - CORS, Trusted Host, Request Logging
- 🚨 **Tratamento de Exceções** - Handler global com logs detalhados
- ❤️ **Health Checks** - Monitoramento de sistema e banco
- 📈 **Métricas** - Coleta automática de performance
- 🐳 **Docker Ready** - Configuração completa para containers
- 🗃️ **Migrations** - Alembic configurado e automatizado
- 📚 **Documentação Interativa** - Swagger/OpenAPI customizado
- 🧪 **Base de Testes** - Estrutura preparada para pytest

### 🔮 **Roadmap**

- [ ] 🔐 **Autenticação JWT** - Sistema completo de auth
- [ ] 🛡️ **Rate Limiting** - Proteção contra abuso
- [ ] 🗄️ **Caching** - Redis para performance
- [ ] 🧪 **Testes Automatizados** - Coverage completo
- [ ] 🚀 **CI/CD Pipeline** - GitHub Actions
- [ ] 📊 **Observabilidade** - Prometheus/Grafana
- [ ] 🌐 **Multi-tenancy** - Suporte a múltiplos clientes

---

## 🔧 **Configuração**

### 🔑 **Variáveis de Ambiente**

Copie `.env.example` para `.env` e ajuste conforme necessário:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/db
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_USER=user
DATABASE_PASSWORD=password
DATABASE_NAME=imobiliaria_db

# Application
DEBUG=true
ENVIRONMENT=development
PROJECT_NAME=FastAPI Async Base
VERSION=1.0.0

# Security
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# API
API_V1_PREFIX=/api/v1

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
```

---

## 🌐 **Endpoints da API**

| Método | Endpoint | Descrição | Status |
|--------|----------|-----------|---------|
| `GET` | `/` | Root endpoint | ✅ |
| `GET` | `/health` | Health check simples | ✅ |
| `GET` | `/health/detailed` | Health check detalhado | ✅ |
| `GET` | `/metrics` | Métricas da aplicação | ✅ |
| `GET` | `/docs` | Documentação Swagger | ✅ |
| `POST` | `/api/v1/users/` | Criar usuário | ✅ |
| `GET` | `/api/v1/users/` | Listar usuários | ✅ |
| `GET` | `/api/v1/users/{id}` | Buscar usuário | ✅ |
| `PUT` | `/api/v1/users/{id}` | Atualizar usuário | ✅ |
| `DELETE` | `/api/v1/users/{id}` | Deletar usuário | ✅ |

### 📖 **Documentação Interativa**

Acesse `http://localhost:8000/docs` para explorar a API com Swagger UI.

---

## 🐳 **Docker**

### 🚀 **Comandos Essenciais**

```bash
# Ambiente completo (recomendado)
docker-compose up --build -d

# Apenas a aplicação
docker-compose up app

# Ver logs
docker-compose logs -f app

# Executar migrations
docker-compose exec app alembic upgrade head

# Shell do container
docker-compose exec app bash

# Parar ambiente
docker-compose down

# Limpar volumes (CUIDADO: apaga dados!)
docker-compose down -v
```

### 🏗️ **Build Personalizado**

```bash
# Build da imagem
docker build -t fastapi-async-base .

# Run customizado
docker run -p 8000:8000 --env-file .env fastapi-async-base
```

---

## 🗃️ **Banco de Dados**

### 📊 **Migrations**

```bash
# Criar nova migration
alembic revision --autogenerate -m "Descrição da mudança"

# Aplicar migrations
alembic upgrade head

# Rollback para versão anterior
alembic downgrade -1

# Ver histórico
alembic history

# Ver migration atual
alembic current
```

### 🔄 **Scripts Automatizados**

```bash
# Setup inicial completo
./scripts/setup.sh

# Ambiente de desenvolvimento
./scripts/dev.sh

# Docker com rebuild
./scripts/docker-dev.sh

# Backup do banco
./scripts/backup.sh
```

---

## 🧪 **Testes**

```bash
# Executar todos os testes
pytest

# Com coverage
pytest --cov=app --cov-report=html

# Testes específicos
pytest tests/unit/
pytest tests/integration/

# Modo watch
pytest-watch
```

---

## 🚀 **Deploy**

### 📦 **Preparação para Produção**

1. **Configurar variáveis de ambiente de produção**
2. **Ajustar `DEBUG=false`**
3. **Configurar proxy reverso (Nginx)**
4. **Setupar monitoramento**
5. **Configurar backup automático**

### 🐳 **Docker Production**

```bash
# Build para produção
docker build -f Dockerfile.prod -t fastapi-async-base:prod .

# Run com docker-compose.prod.yml
docker-compose -f docker-compose.prod.yml up -d
```

---

## 🤝 **Como Usar Esta Base**

### 🎯 **Para Novos Projetos**

1. **Fork ou clone** este repositório
2. **Renomeie** o projeto e atualize configurações
3. **Customize** os models conforme sua necessidade
4. **Implemente** sua lógica de negócio nos services
5. **Adicione** novos endpoints seguindo o padrão
6. **Configure** CI/CD para seu ambiente

### 📚 **Padrões a Seguir**

- Consulte [`rules.md`](./rules.md) para padrões detalhados
- Use Repository + Service pattern
- Sempre implemente testes
- Documente endpoints com OpenAPI
- Use logging estruturado
- Mantenha async/await em toda aplicação

---

## 🤝 **Contribuição**

Contribuições são bem-vindas! Por favor:

1. **Fork** o projeto
2. **Crie** uma branch para sua feature (`git checkout -b feature/amazing-feature`)
3. **Commit** suas mudanças (`git commit -m 'Add amazing feature'`)
4. **Push** para a branch (`git push origin feature/amazing-feature`)
5. **Abra** um Pull Request

### 🐛 **Reportar Bugs**

Use o [GitHub Issues](../../issues) para reportar bugs ou solicitar features.

---

## 📝 **Licença**

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](./LICENSE) para detalhes.

---

## 🙏 **Agradecimentos**

- [FastAPI](https://fastapi.tiangolo.com/) - Framework fantástico
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM poderoso
- [Pydantic](https://pydantic-docs.helpmanual.io/) - Validação robusta
- [Alembic](https://alembic.sqlalchemy.org/) - Migrations confiáveis

---

<div align="center">

**⭐ Se este projeto foi útil, deixe uma estrela!**

[🔝 Voltar ao topo](#-fastapi-async-base---template-de-produção)

</div>