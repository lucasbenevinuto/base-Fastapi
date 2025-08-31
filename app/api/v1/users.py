from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.db.database import get_db
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.services.user import UserService

router = APIRouter()
user_service = UserService()


@router.post("/", response_model=UserResponse)
async def create_user(
    user: UserCreate, 
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    request_id = getattr(request.state, "request_id", None)
    return await user_service.create_user(db, user, request_id)


@router.get("/", response_model=List[UserResponse])
async def read_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    active_only: bool = Query(False, description="Filter only active users"),
    name_search: Optional[str] = Query(None, min_length=2, description="Search users by name"),
    db: AsyncSession = Depends(get_db)
):
    if name_search:
        return await user_service.search_users_by_name(db, name_search, skip, limit)
    elif active_only:
        return await user_service.get_active_users(db, skip, limit)
    else:
        return await user_service.get_multi(db, skip, limit)


@router.get("/{user_id}", response_model=UserResponse)
async def read_user(user_id: int, db: AsyncSession = Depends(get_db)):
    return await user_service.get(db, user_id)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int, 
    user_update: UserUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    request_id = getattr(request.state, "request_id", None)
    return await user_service.update_user(db, user_id, user_update, request_id)


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    request_id = getattr(request.state, "request_id", None)
    return await user_service.delete_user(db, user_id, request_id)


@router.patch("/{user_id}/deactivate", response_model=UserResponse)
async def deactivate_user(
    user_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    request_id = getattr(request.state, "request_id", None)
    return await user_service.deactivate_user(db, user_id, request_id)