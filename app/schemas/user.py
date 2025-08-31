from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Optional

from app.validators.common import UserValidators


class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    is_active: bool = Field(default=True, description="Whether the user is active")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        return UserValidators.validate_user_name(v)

    @field_validator('email')
    @classmethod
    def validate_email_domain(cls, v):
        return UserValidators.validate_user_email(str(v))


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100, description="User's full name")
    email: Optional[EmailStr] = Field(None, description="User's email address")
    is_active: Optional[bool] = Field(None, description="Whether the user is active")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        return UserValidators.validate_user_name(v)

    @field_validator('email')
    @classmethod
    def validate_email_domain(cls, v):
        return UserValidators.validate_user_email(str(v) if v else None)


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True