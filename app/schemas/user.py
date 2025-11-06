from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID

from app.validators.common import UserValidators


class UserBase(BaseModel):
    """Base schema para dados do perfil do usuário (sem autenticação)"""
    name: str = Field(..., min_length=2, max_length=100, description="User's full name")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        return UserValidators.validate_user_name(v)


class UserProfileCreate(UserBase):
    """Schema para criar perfil adicional após registro no Supabase"""
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    avatar_url: Optional[str] = Field(None, max_length=500, description="Avatar URL")
    bio: Optional[str] = Field(None, max_length=500, description="User bio")


class UserProfileUpdate(BaseModel):
    """Schema para atualizar perfil do usuário"""
    name: Optional[str] = Field(None, min_length=2, max_length=100, description="User's full name")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    avatar_url: Optional[str] = Field(None, max_length=500, description="Avatar URL")
    bio: Optional[str] = Field(None, max_length=500, description="User bio")
    preferences: Optional[Dict[str, Any]] = Field(None, description="User preferences")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if v is not None:
            return UserValidators.validate_user_name(v)
        return v


class UserResponse(BaseModel):
    """Schema de resposta com dados completos do usuário"""
    id: UUID
    name: str
    email: Optional[str]
    phone: Optional[str]
    avatar_url: Optional[str]
    bio: Optional[str]
    role: str
    is_active: bool
    is_premium: bool
    preferences: Optional[Dict[str, Any]]
    user_metadata: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True