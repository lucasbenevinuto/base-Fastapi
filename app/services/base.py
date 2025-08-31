from typing import TypeVar, Generic, Type, Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from pydantic import BaseModel

from app.repositories.base import BaseRepository
from app.core.logging import get_logger

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)
RepositoryType = TypeVar("RepositoryType", bound=BaseRepository)

logger = get_logger(__name__)


class BaseService(Generic[ModelType, CreateSchemaType, UpdateSchemaType, RepositoryType]):
    def __init__(self, repository: RepositoryType):
        self.repository = repository

    async def get(self, db: AsyncSession, id: int) -> ModelType:
        if id <= 0:
            raise HTTPException(status_code=400, detail="ID must be positive")
        
        obj = await self.repository.get(db, id)
        if not obj:
            raise HTTPException(status_code=404, detail="Resource not found")
        
        return obj

    async def get_multi(
        self, 
        db: AsyncSession, 
        skip: int = 0, 
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[ModelType]:
        if skip < 0:
            raise HTTPException(status_code=400, detail="Skip must be non-negative")
        if limit <= 0 or limit > 1000:
            raise HTTPException(status_code=400, detail="Limit must be between 1 and 1000")
        
        return await self.repository.get_multi(db, skip, limit, filters)

    async def create(self, db: AsyncSession, obj_in: CreateSchemaType) -> ModelType:
        try:
            return await self.repository.create(db, obj_in)
        except Exception as e:
            logger.error(f"Error creating resource: {str(e)}")
            raise HTTPException(status_code=400, detail="Error creating resource")

    async def update(
        self, 
        db: AsyncSession, 
        id: int, 
        obj_in: UpdateSchemaType
    ) -> ModelType:
        if id <= 0:
            raise HTTPException(status_code=400, detail="ID must be positive")
        
        db_obj = await self.repository.get(db, id)
        if not db_obj:
            raise HTTPException(status_code=404, detail="Resource not found")
        
        # Verify if there's at least one field to update
        update_data = obj_in.model_dump(exclude_unset=True) if hasattr(obj_in, 'model_dump') else obj_in.dict(exclude_unset=True)
        if not update_data:
            raise HTTPException(status_code=400, detail="At least one field must be provided for update")
        
        try:
            return await self.repository.update(db, db_obj, obj_in)
        except Exception as e:
            logger.error(f"Error updating resource: {str(e)}")
            raise HTTPException(status_code=400, detail="Error updating resource")

    async def delete(self, db: AsyncSession, id: int) -> Dict[str, str]:
        if id <= 0:
            raise HTTPException(status_code=400, detail="ID must be positive")
        
        deleted = await self.repository.delete(db, id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Resource not found")
        
        return {"message": "Resource deleted successfully"}

    async def exists(self, db: AsyncSession, id: int) -> bool:
        return await self.repository.exists(db, id)

    async def count(self, db: AsyncSession, filters: Optional[Dict[str, Any]] = None) -> int:
        return await self.repository.count(db, filters)