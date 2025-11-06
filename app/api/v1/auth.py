from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Dict, Any
from uuid import UUID

from app.core.supabase import get_supabase_client
from app.core.auth import get_current_user
from app.core.logging import get_logger
from app.db.database import get_db
from app.schemas.user import UserProfileCreate, UserResponse
from app.services.user import UserService

router = APIRouter()
user_service = UserService()
logger = get_logger(__name__)


class SignUpRequest(BaseModel):
    """Schema para registro de novo usuário"""
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=6, description="User's password (min 6 characters)")
    name: str = Field(..., min_length=2, max_length=100, description="User's full name")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    avatar_url: Optional[str] = Field(None, max_length=500, description="Avatar URL")


class SignInRequest(BaseModel):
    """Schema para login"""
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., description="User's password")


class SignInResponse(BaseModel):
    """Schema de resposta do login"""
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]
    profile: Optional[UserResponse] = None


class RefreshTokenRequest(BaseModel):
    """Schema para refresh token"""
    refresh_token: str = Field(..., description="Refresh token")


@router.post("/signup", response_model=SignInResponse, status_code=status.HTTP_201_CREATED)
async def sign_up(
    data: SignUpRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Registra novo usuário no Supabase Auth e cria perfil adicional no banco

    - Cria usuário no Supabase Auth (gerencia email/senha)
    - Cria perfil adicional no banco local (dados extras)
    - Retorna token de acesso e dados do usuário
    """
    supabase = get_supabase_client()

    try:
        # 1. Cria usuário no Supabase Auth
        logger.info(f"Creating user in Supabase Auth: {data.email}")

        auth_response = supabase.auth.sign_up({
            "email": data.email,
            "password": data.password,
        })

        if not auth_response.user:
            logger.error("Failed to create user in Supabase Auth")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create user account"
            )

        # 2. Cria perfil adicional no banco local
        logger.info(f"Creating user profile for user ID: {auth_response.user.id}")

        try:
            profile = await user_service.create_user_profile(
                db=db,
                auth_user_id=UUID(auth_response.user.id),
                name=data.name,
                email=data.email,
                phone=data.phone,
                avatar_url=data.avatar_url
            )

            logger.info(f"User profile created successfully: {profile.id}")

        except Exception as e:
            # Se falhar ao criar perfil, tenta remover usuário do Supabase
            logger.error(f"Failed to create user profile: {str(e)}")
            # TODO: Implementar rollback do Supabase se necessário
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user profile"
            )

        # 3. Retorna token e dados
        return SignInResponse(
            access_token=auth_response.session.access_token if auth_response.session else "",
            token_type="bearer",
            user={
                "id": auth_response.user.id,
                "email": auth_response.user.email,
                "created_at": str(auth_response.user.created_at)
            },
            profile=UserResponse.model_validate(profile)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Signup error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/signin", response_model=SignInResponse)
async def sign_in(
    data: SignInRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Realiza login via Supabase Auth

    - Valida credenciais no Supabase
    - Retorna token JWT
    - Busca dados de perfil do banco local
    """
    supabase = get_supabase_client()

    try:
        logger.info(f"User login attempt: {data.email}")

        # 1. Autentica no Supabase
        auth_response = supabase.auth.sign_in_with_password({
            "email": data.email,
            "password": data.password
        })

        if not auth_response.user or not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # 2. Busca perfil do usuário no banco local
        try:
            profile = await user_service.get_by_auth_id(
                db=db,
                auth_user_id=UUID(auth_response.user.id)
            )
            logger.info(f"User logged in successfully: {auth_response.user.id}")

        except Exception as e:
            logger.warning(f"User profile not found: {str(e)}")
            profile = None

        # 3. Retorna token e dados
        return SignInResponse(
            access_token=auth_response.session.access_token,
            token_type="bearer",
            user={
                "id": auth_response.user.id,
                "email": auth_response.user.email,
                "created_at": str(auth_response.user.created_at)
            },
            profile=UserResponse.model_validate(profile) if profile else None
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )


@router.post("/signout")
async def sign_out(current_user: Dict = Depends(get_current_user)):
    """
    Realiza logout (invalida token no Supabase)
    """
    supabase = get_supabase_client()

    try:
        logger.info(f"User logout: {current_user['id']}")
        supabase.auth.sign_out()
        return {"message": "Logged out successfully"}

    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        # Mesmo que falhe, retorna sucesso (token já não será válido)
        return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: Dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Retorna dados completos do usuário autenticado

    - Valida token JWT
    - Busca perfil completo do banco
    """
    try:
        logger.debug(f"Fetching profile for user: {current_user['id']}")

        profile = await user_service.get_by_auth_id(
            db=db,
            auth_user_id=UUID(current_user["id"])
        )

        if not profile:
            logger.error(f"Profile not found for authenticated user: {current_user['id']}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User profile not found"
            )

        return UserResponse.model_validate(profile)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching user profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch user profile"
        )


@router.post("/refresh", response_model=SignInResponse)
async def refresh_token(
    data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Renova o access token usando o refresh token
    """
    supabase = get_supabase_client()

    try:
        logger.info("Refreshing access token")

        # Renova a sessão com o refresh token
        auth_response = supabase.auth.refresh_session(data.refresh_token)

        if not auth_response.user or not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        # Busca perfil do usuário
        try:
            profile = await user_service.get_by_auth_id(
                db=db,
                auth_user_id=UUID(auth_response.user.id)
            )
        except Exception:
            profile = None

        return SignInResponse(
            access_token=auth_response.session.access_token,
            token_type="bearer",
            user={
                "id": auth_response.user.id,
                "email": auth_response.user.email
            },
            profile=UserResponse.model_validate(profile) if profile else None
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token refresh error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Failed to refresh token"
        )


@router.post("/reset-password")
async def reset_password(email: EmailStr):
    """
    Envia email para resetar senha via Supabase
    """
    supabase = get_supabase_client()

    try:
        logger.info(f"Password reset requested for: {email}")

        supabase.auth.reset_password_email(email)

        return {
            "message": "If the email exists, a password reset link has been sent"
        }

    except Exception as e:
        logger.error(f"Password reset error: {str(e)}")
        # Sempre retorna sucesso para não revelar se o email existe
        return {
            "message": "If the email exists, a password reset link has been sent"
        }
