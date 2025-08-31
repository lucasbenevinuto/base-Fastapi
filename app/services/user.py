from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.repositories.user import UserRepository
from app.services.base import BaseService
from app.core.logging import get_logger

logger = get_logger(__name__)


class UserService(BaseService[User, UserCreate, UserUpdate, UserRepository]):
    def __init__(self):
        super().__init__(UserRepository())

    async def create_user(self, db: AsyncSession, user_data: UserCreate, request_id: Optional[str] = None) -> User:
        # Business logic: Check if email already exists
        existing_user = await self.repository.get_by_email(db, user_data.email)
        if existing_user:
            logger.warning(
                "Attempt to create user with existing email",
                extra={
                    "request_id": request_id,
                    "email": user_data.email,
                    "action": "user_creation_failed",
                    "reason": "email_already_exists"
                }
            )
            raise HTTPException(status_code=400, detail="Email already registered")
        
        user = await self.create(db, user_data)
        
        logger.info(
            "User created successfully",
            extra={
                "request_id": request_id,
                "user_id": user.id,
                "user_email": user.email,
                "action": "user_created",
                "business_context": "user_registration"
            }
        )
        
        return user

    async def update_user(
        self, 
        db: AsyncSession, 
        user_id: int, 
        user_data: UserUpdate,
        request_id: Optional[str] = None
    ) -> User:
        # Business logic: Check if new email already exists (if email is being updated)
        if user_data.email:
            existing_user = await self.repository.get_by_email(db, user_data.email)
            if existing_user and existing_user.id != user_id:
                logger.warning(
                    "Attempt to update user with existing email",
                    extra={
                        "request_id": request_id,
                        "user_id": user_id,
                        "email": user_data.email,
                        "action": "user_update_failed",
                        "reason": "email_already_exists"
                    }
                )
                raise HTTPException(status_code=400, detail="Email already registered")
        
        user = await self.update(db, user_id, user_data)
        
        logger.info(
            "User updated successfully",
            extra={
                "request_id": request_id,
                "user_id": user.id,
                "user_email": user.email,
                "action": "user_updated",
                "business_context": "user_profile_update"
            }
        )
        
        return user

    async def delete_user(self, db: AsyncSession, user_id: int, request_id: Optional[str] = None) -> Dict[str, str]:
        # Business logic: Log user deletion for audit purposes
        user = await self.get(db, user_id)  # This will raise 404 if not found
        
        result = await self.delete(db, user_id)
        
        logger.info(
            "User deleted successfully",
            extra={
                "request_id": request_id,
                "user_id": user_id,
                "user_email": user.email,
                "action": "user_deleted",
                "business_context": "user_account_removal"
            }
        )
        
        return result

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
        user_id: int,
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