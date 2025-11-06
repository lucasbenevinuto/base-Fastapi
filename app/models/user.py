from sqlalchemy import Column, String, Boolean, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.db.base_class import BaseModel


class User(BaseModel):
    __tablename__ = "users"

    # UUID do Supabase Auth como chave primária
    # Sobrescreve o id do BaseModel
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    # Dados básicos (email vem do Supabase mas duplicamos para queries)
    name = Column(String(100), nullable=False)
    email = Column(String(255), index=True, nullable=True)  # Sincronizado com Supabase Auth

    # Dados adicionais de perfil
    phone = Column(String(20), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    bio = Column(Text, nullable=True)

    # Campos de negócio
    role = Column(String(50), default="user")  # user, admin, etc
    is_active = Column(Boolean, default=True)
    is_premium = Column(Boolean, default=False)

    # Preferências e metadados (JSON flexível)
    preferences = Column(JSON, nullable=True, default=dict)
    user_metadata = Column(JSON, nullable=True, default=dict)  # Renomeado de 'metadata' (reservado)