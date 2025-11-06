from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User, BaseModel, BaseModel]):
    def __init__(self):
        super().__init__(User)

    async def get_by_auth_id(self, db: AsyncSession, auth_user_id: UUID) -> Optional[User]:
        """Busca usuário pelo UUID do Supabase Auth"""
        result = await db.execute(select(User).where(User.id == auth_user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """Busca usuário pelo email"""
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_active_users(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[User]:
        """Lista apenas usuários ativos"""
        result = await db.execute(
            select(User)
            .where(User.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def search_by_name(self, db: AsyncSession, name: str, skip: int = 0, limit: int = 100) -> List[User]:
        """Busca usuários por nome (case-insensitive)"""
        result = await db.execute(
            select(User)
            .where(User.name.ilike(f"%{name}%"))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def deactivate_user(self, db: AsyncSession, user_id: UUID) -> Optional[User]:
        """Desativa um usuário (soft delete)"""
        user = await self.get_by_auth_id(db, user_id)
        if user:
            user.is_active = False
            await db.flush()
            await db.refresh(user)
        return user

    async def create_profile(
        self,
        db: AsyncSession,
        auth_user_id: UUID,
        name: str,
        email: str,
        **kwargs
    ) -> User:
        """Cria perfil de usuário com UUID do Supabase"""
        user_data = {
            "id": auth_user_id,
            "name": name,
            "email": email,
            **kwargs
        }

        user = User(**user_data)
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user