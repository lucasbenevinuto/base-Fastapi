from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Detecta tipo de conexão
is_pooler_transaction = ":6543/" in settings.database_url and "pooler.supabase.com" in settings.database_url
is_pooler_session = ":5432/" in settings.database_url and "pooler.supabase.com" in settings.database_url
is_direct = "db." in settings.database_url and ":5432/" in settings.database_url

if is_pooler_transaction:
    logger.warning("⚠️ Pooler TRANSACTION mode detectado (porta 6543)")
    logger.error("❌ Transaction mode NÃO suporta prepared statements!")
    logger.info("💡 Mude para Session mode (porta 5432) ou conexão direta")
elif is_pooler_session:
    logger.info("✅ Pooler SESSION mode detectado (porta 5432)")
    logger.info("🏊 Usando pooling gerenciado pelo Supabase")
elif is_direct:
    logger.info("✅ Conexão DIRETA detectada (porta 5432)")
    logger.info("🔧 Usando pool local do SQLAlchemy")

database_url = settings.database_url

# Engine com configurações específicas por tipo de conexão
if is_pooler_transaction:
    # Transaction Mode - NÃO SUPORTA prepared statements
    logger.critical("🚨 ERRO: Transaction mode não funciona! Use Session mode ou conexão direta")
    engine = create_async_engine(
        database_url,
        echo=settings.debug,
        future=True,
        poolclass=NullPool,
        connect_args={
            "statement_cache_size": 0,
            "server_settings": {
                "application_name": "fastapi_imobiliaria_api"
            }
        }
    )

elif is_pooler_session:
    # Session Mode - SUPORTA prepared statements + pooling do Supabase
    logger.info("🔧 Configurando para Session Mode com pool reduzido (pooler gerencia)")
    engine = create_async_engine(
        database_url,
        echo=settings.debug,
        future=True,
        # Pool pequeno local (pooler já faz pooling)
        pool_size=5,
        max_overflow=10,
        pool_timeout=30,
        pool_recycle=300,  # 5min - recicla mais rápido com pooler
        pool_pre_ping=True,
        connect_args={
            "statement_cache_size": 100,  # Prepared statements habilitados
            "server_settings": {
                "application_name": "fastapi_imobiliaria_api"
            }
        }
    )

else:
    # Conexão Direta - Pool local completo
    logger.info("🔧 Configurando pool local completo")
    engine = create_async_engine(
        database_url,
        echo=settings.debug,
        future=True,
        pool_size=10,
        max_overflow=20,
        pool_timeout=30,
        pool_recycle=3600,  # 1h
        pool_pre_ping=True,
        connect_args={
            "statement_cache_size": 100,
            "server_settings": {
                "application_name": "fastapi_imobiliaria_api"
            }
        }
    )

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

Base = declarative_base()


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def reset_database_pool():
    """
    Reseta o pool de conexões do banco de dados.
    Útil quando há problemas com prepared statements no pgbouncer.
    """
    global engine
    await engine.dispose()
    logger.info("♻️ Pool de conexões resetado")