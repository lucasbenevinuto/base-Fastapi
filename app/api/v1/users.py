from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict
from uuid import UUID

from app.db.database import get_db
from app.schemas.user import UserProfileUpdate, UserResponse
from app.services.user import UserService
from app.core.auth import get_current_user, require_role

router = APIRouter()
user_service = UserService()


@router.get("/profile", response_model=UserResponse)
async def get_my_profile(
    current_user: Dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Retorna o perfil do usuário autenticado

    Requer: Bearer token no header Authorization
    """
    return await user_service.get_by_auth_id(db, UUID(current_user["id"]))


@router.put("/profile", response_model=UserResponse)
async def update_my_profile(
    profile_update: UserProfileUpdate,
    current_user: Dict = Depends(get_current_user),
    request: Request = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Atualiza o perfil do usuário autenticado

    Requer: Bearer token no header Authorization
    """
    request_id = getattr(request.state, "request_id", None) if request else None
    return await user_service.update_user_profile(
        db,
        UUID(current_user["id"]),
        profile_update,
        request_id
    )


@router.get("/", response_model=List[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    active_only: bool = Query(False, description="Filter only active users"),
    name_search: Optional[str] = Query(None, min_length=2, description="Search users by name"),
    current_user: Dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Lista usuários (requer autenticação)

    - Busca por nome se fornecido
    - Filtra apenas ativos se active_only=true
    - Paginação via skip/limit

    Requer: Bearer token no header Authorization
    """
    if name_search:
        return await user_service.search_users_by_name(db, name_search, skip, limit)
    elif active_only:
        return await user_service.get_active_users(db, skip, limit)
    else:
        return await user_service.get_multi(db, skip, limit)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: UUID,
    current_user: Dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Retorna dados públicos de um usuário pelo ID

    Requer: Bearer token no header Authorization
    """
    return await user_service.get_by_auth_id(db, user_id)


@router.patch("/{user_id}/deactivate", response_model=UserResponse)
async def deactivate_user(
    user_id: UUID,
    current_user: Dict = Depends(require_role(["admin"])),
    request: Request = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Desativa um usuário (apenas admins)

    Requer: Bearer token com role 'admin'
    """
    request_id = getattr(request.state, "request_id", None) if request else None
    return await user_service.deactivate_user(db, user_id, request_id)