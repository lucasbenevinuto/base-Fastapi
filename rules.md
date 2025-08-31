# 📋 Regras e Padrões de Desenvolvimento

## 🎯 Objetivo

Este documento estabelece padrões e regras para manter a consistência, qualidade e reutilização do código neste projeto FastAPI.

---

## 🏗️ Arquitetura e Estrutura

### 📁 Organização de Diretórios

```
app/
├── api/                    # Endpoints organizados por versão
│   └── v1/                # Versão 1 da API
├── core/                  # Configurações e utilitários centrais
│   ├── config.py         # Configurações da aplicação
│   ├── middleware.py     # Middlewares customizados
│   ├── exceptions.py     # Exception handlers
│   ├── logging.py        # Sistema de logging
│   ├── health.py         # Health checks
│   └── metrics/          # Sistema de métricas
├── db/                   # Database e configuração ORM
│   ├── database.py       # Conexão e sessões
│   └── base_class.py     # Base classes para models
├── models/               # SQLAlchemy models
├── schemas/              # Pydantic schemas
├── repositories/         # Data access layer
├── services/             # Business logic layer
└── validators/           # Validadores customizados
```

### 🔄 Padrão Repository + Service

**OBRIGATÓRIO**: Seguir o padrão Repository + Service para todas as operações:

1. **Repository**: Acesso aos dados (CRUD)
2. **Service**: Lógica de negócio
3. **API**: Endpoints (apenas validação e chamadas ao service)

---

## 📚 Documentação OpenAPI/Swagger

### 🎨 Padrões de Documentação

#### 1. Configuração Principal

```python
# app/core/docs.py - Configuração centralizada
def custom_openapi_schema(app: FastAPI):
    openapi_schema = get_openapi(
        title="[Nome do Sistema] - API Completa",
        version="1.0.0",
        description="""
        # 🎯 [Nome do Sistema]
        
        ## Visão Geral
        [Descrição detalhada do sistema]
        
        ### 📋 Funcionalidades Principais
        - **Feature 1**: Descrição clara
        - **Feature 2**: Descrição clara
        
        ### 🔧 Recursos Técnicos
        - **Assíncrono**: Performance otimizada
        - **Autenticação JWT**: Sistema seguro
        - **Rate Limiting**: Proteção contra abuso
        
        ### 🚀 Começando
        1. Obtenha token em `/auth/login`
        2. Use: `Authorization: Bearer <token>`
        3. Consulte exemplos nos endpoints
        """,
        routes=app.routes,
    )
```

#### 2. Tags Padronizadas

**OBRIGATÓRIO**: Usar emojis e categorização clara:

```python
tags = [
    {"name": "🔐 Auth", "description": "Autenticação e autorização"},
    {"name": "👥 Users", "description": "Gestão de usuários"},
    {"name": "📊 Reports", "description": "Relatórios e analytics"},
    {"name": "❤️ Health", "description": "Monitoramento do sistema"}
]
```

#### 3. Schemas com Documentação Rica

```python
class UserCreate(BaseModel):
    name: str = Field(
        ..., 
        min_length=2, 
        max_length=100,
        description="Nome completo do usuário",
        example="João Silva Santos"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "João Silva Santos",
                "email": "joao.silva@email.com"
            }
        }
```

#### 4. Endpoints Detalhados

```python
@router.post(
    "/",
    response_model=UserResponse,
    status_code=201,
    summary="🆕 Criar novo usuário",
    description="""
    ## Funcionalidade detalhada
    
    ### Validações:
    - ✅ Email único
    - ✅ Senha forte
    
    ### Processo:
    1. Validação
    2. Hash da senha
    3. Criação no BD
    """,
    responses={
        201: {"description": "Sucesso", "content": {...}},
        400: {"description": "Erro", "content": {...}}
    },
    tags=["👥 Users"]
)
```

---

## 🔐 Segurança

### 🛡️ Regras Obrigatórias

1. **Nunca** hardcode secrets no código
2. **Sempre** validar inputs
3. **Sempre** usar HTTPS em produção
4. **Sempre** implementar rate limiting
5. **Nunca** logar senhas ou tokens

### 🔑 Autenticação JWT

```python
# Padrão para endpoints protegidos
@router.get("/protected")
async def protected_endpoint(
    current_user: User = Depends(get_current_active_user)
):
    return {"user": current_user}
```

---

## 📊 Logging e Monitoramento

### 📝 Padrão de Logging

```python
from app.core.logging import get_logger

logger = get_logger(__name__)

# Sempre usar structured logging
logger.info(
    "User created successfully",
    extra={
        "user_id": user.id,
        "email": user.email,
        "request_id": request_id
    }
)
```

### ❤️ Health Checks

**OBRIGATÓRIO**: Implementar health checks em:
- `/health` - Simples
- `/health/detailed` - Completo com métricas

---

## 🗃️ Database

### 📋 Padrão de Models

```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True, nullable=False)
```

### 🔄 Migrations

**OBRIGATÓRIO**: Sempre criar migrations para mudanças no schema:

```bash
# Gerar migration
alembic revision --autogenerate -m "Add user table"

# Aplicar migration  
alembic upgrade head
```

---

## 🧪 Testes

### 📋 Estrutura de Testes

```
tests/
├── unit/                 # Testes unitários
│   ├── test_services/
│   ├── test_repositories/
│   └── test_validators/
├── integration/          # Testes de integração
│   ├── test_api/
│   └── test_database/
└── conftest.py          # Configurações pytest
```

### ✅ Padrões de Teste

```python
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_user_success(client: AsyncClient, db_session):
    """Test successful user creation"""
    payload = {
        "name": "Test User",
        "email": "test@example.com"
    }
    
    response = await client.post("/api/v1/users/", json=payload)
    
    assert response.status_code == 201
    assert response.json()["email"] == payload["email"]
```

---

## 🚀 Deployment

### 🐳 Docker

**OBRIGATÓRIO**: Usar multi-stage builds:

```dockerfile
FROM python:3.11-slim as builder
# Build dependencies

FROM python:3.11-slim as runtime  
# Runtime image
```

### 🔄 CI/CD

**OBRIGATÓRIO**: Pipeline deve incluir:
1. **Lint**: ruff, black, mypy
2. **Tests**: pytest com coverage
3. **Security**: bandit scan
4. **Build**: Docker image
5. **Deploy**: Automated deployment

---

## 📈 Performance

### ⚡ Regras de Performance

1. **Sempre** usar async/await
2. **Sempre** implementar paginação
3. **Sempre** usar índices adequados no DB
4. **Considerar** caching para dados frequentes
5. **Monitorar** métricas de performance

### 📊 Métricas Obrigatórias

```python
# Sempre capturar métricas
metrics_collector.record_request(
    method=request.method,
    endpoint=endpoint,
    status_code=response.status_code,
    response_time=process_time
)
```

---

## 🔧 Configurações

### ⚙️ Padrão de Settings

```python
class Settings(BaseSettings):
    # Database
    database_url: str
    
    # Security
    secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24
    
    # API
    api_v1_prefix: str = "/api/v1"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
```

---

## 📝 Convenções de Código

### 🎨 Style Guide

1. **Formatação**: Black + isort
2. **Linting**: Ruff
3. **Type Hints**: mypy (strict mode)
4. **Docstrings**: Google style

### 📛 Nomenclatura

```python
# Classes: PascalCase
class UserService:
    pass

# Funções: snake_case
async def create_user():
    pass

# Constantes: UPPER_CASE
MAX_USERS = 1000

# Variáveis: snake_case
user_email = "test@example.com"
```

---

## 🚨 Exception Handling

### 🛠️ Padrão de Exceções

```python
# Custom exceptions
class CustomHTTPException(HTTPException):
    def __init__(self, status_code: int, detail: str, error_code: str = None):
        super().__init__(status_code, detail)
        self.error_code = error_code

# Usage
raise CustomHTTPException(
    status_code=400,
    detail="Email already exists",
    error_code="EMAIL_EXISTS"
)
```

---

## 📋 Checklist de Qualidade

### ✅ Antes de Fazer Commit

- [ ] Código formatado (black, isort)
- [ ] Linting OK (ruff)
- [ ] Type hints OK (mypy)
- [ ] Testes passando
- [ ] Documentação atualizada
- [ ] Logs estruturados
- [ ] Exception handling adequado
- [ ] Performance considerada

### ✅ Antes de Deploy

- [ ] Migrations testadas
- [ ] Environment variables configuradas
- [ ] Health checks funcionando
- [ ] Métricas implementadas
- [ ] Logs configurados
- [ ] Backup do banco
- [ ] Rollback plan definido

---

## 🔄 Versionamento

### 📊 Semantic Versioning

- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes

### 🗂️ API Versioning

```python
# Sempre versionar APIs
/api/v1/users/
/api/v2/users/  # Quando houver breaking changes
```

---

## 📞 Suporte e Dúvidas

### 🆘 Em Caso de Dúvidas

1. Consulte este documento
2. Verifique exemplos no código
3. Consulte a documentação do FastAPI
4. Abra issue no projeto

### 🔄 Atualizações

Este documento deve ser atualizado sempre que:
- Novos padrões forem estabelecidos
- Ferramentas forem alteradas
- Melhores práticas forem identificadas

---

**🎯 Lembre-se**: Estes padrões existem para garantir qualidade, consistência e facilitar a manutenção. Siga-os sempre!