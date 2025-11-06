from typing import Optional, List, Dict, Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models.user import User
from app.schemas.user import UserProfileUpdate
from app.repositories.user import UserRepository
from app.services.base import BaseService
from app.core.logging import get_logger
from pydantic import BaseModel

logger = get_logger(__name__)


class UserService(BaseService[User, BaseModel, UserProfileUpdate, UserRepository]):
    def __init__(self):
        super().__init__(UserRepository())

    async def create_user_profile(
        self,
        db: AsyncSession,
        auth_user_id: UUID,
        name: str,
        email: str,
        phone: Optional[str] = None,
        avatar_url: Optional[str] = None,
        **kwargs
    ) -> User:
        """
        Cria perfil de usuário após registro no Supabase Auth

        Args:
            db: Sessão do banco de dados
            auth_user_id: UUID do usuário no Supabase Auth
            name: Nome do usuário
            email: Email do usuário
            phone: Telefone (opcional)
            avatar_url: URL do avatar (opcional)

        Returns:
            User criado
        """
        logger.info(
            f"Creating user profile for Supabase Auth ID: {auth_user_id}",
            extra={"auth_user_id": str(auth_user_id), "email": email}
        )

        # Verifica se já existe perfil para este auth_user_id
        existing_user = await self.repository.get_by_auth_id(db, auth_user_id)
        if existing_user:
            logger.warning(
                f"User profile already exists for auth_user_id: {auth_user_id}",
                extra={"existing_user_id": str(existing_user.id)}
            )
            raise HTTPException(status_code=400, detail="User profile already exists")

        # Cria o perfil
        user = await self.repository.create_profile(
            db=db,
            auth_user_id=auth_user_id,
            name=name,
            email=email,
            phone=phone,
            avatar_url=avatar_url,
            **kwargs
        )

        logger.info(
            f"User profile created successfully: {user.id}",
            extra={"user_id": str(user.id), "email": user.email}
        )

        return user

    async def get_by_auth_id(self, db: AsyncSession, auth_user_id: UUID) -> Optional[User]:
        """Busca usuário pelo UUID do Supabase Auth"""
        user = await self.repository.get_by_auth_id(db, auth_user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User profile not found")
        return user

    async def update_user_profile(
        self,
        db: AsyncSession,
        auth_user_id: UUID,
        profile_data: UserProfileUpdate,
        request_id: Optional[str] = None
    ) -> User:
        """
        Atualiza perfil do usuário autenticado

        Args:
            db: Sessão do banco de dados
            auth_user_id: UUID do usuário autenticado
            profile_data: Dados para atualizar
            request_id: ID da requisição para logging

        Returns:
            User atualizado
        """
        user = await self.get_by_auth_id(db, auth_user_id)

        # Atualiza apenas os campos fornecidos
        update_data = profile_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(user, field, value)

        await db.flush()
        await db.refresh(user)

        logger.info(
            "User profile updated successfully",
            extra={
                "request_id": request_id,
                "user_id": str(user.id),
                "updated_fields": list(update_data.keys())
            }
        )

        return user

    async def get_active_users(
        self, 
        db: AsyncSession, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[User]:
        return await self.repository.get_active_users(db, skip, limit)

    async def search_users_by_name(
        self, 
        db: AsyncSession, 
        name: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[User]:
        if not name or len(name.strip()) < 2:
            raise HTTPException(status_code=400, detail="Search name must have at least 2 characters")
        
        return await self.repository.search_by_name(db, name.strip(), skip, limit)

    async def deactivate_user(
        self,
        db: AsyncSession,
        user_id: UUID,  # Corrigido: UUID em vez de int
        request_id: Optional[str] = None
    ) -> User:
        user = await self.repository.deactivate_user(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        logger.info(
            "User deactivated",
            extra={
                "request_id": request_id,
                "user_id": user_id,
                "user_email": user.email,
                "action": "user_deactivated",
                "business_context": "user_account_management"
            }
        )
        
        return user