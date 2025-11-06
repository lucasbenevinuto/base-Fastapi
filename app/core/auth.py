from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
import jwt
from typing import Dict, Optional
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, any]:
    """
    Valida o token JWT do Supabase e retorna os dados do usuário autenticado

    Args:
        credentials: Credenciais HTTP Bearer com o token JWT

    Returns:
        Dict com informações do usuário (id, email, role)

    Raises:
        HTTPException: Se o token for inválido ou expirado
    """
    token = credentials.credentials

    if not settings.supabase_jwt_secret:
        logger.error("Supabase JWT secret not configured")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication configuration error"
        )

    try:
        # Decodifica o JWT usando o secret do Supabase
        payload = jwt.decode(
            token,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            audience="authenticated"
        )

        user_id = payload.get("sub")  # UUID do usuário no Supabase Auth
        email = payload.get("email")
        role = payload.get("role", "authenticated")

        if not user_id:
            logger.warning("Token without user ID", extra={"payload": payload})
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user ID"
            )

        logger.debug(
            "User authenticated successfully",
            extra={"user_id": user_id, "email": email, "role": role}
        )

        return {
            "id": user_id,
            "email": email,
            "role": role,
            "metadata": payload.get("user_metadata", {}),
            "app_metadata": payload.get("app_metadata", {})
        }

    except jwt.ExpiredSignatureError:
        logger.warning("Expired token presented")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except jwt.InvalidTokenError as e:
        logger.warning(f"Invalid token: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except Exception as e:
        logger.error(f"Unexpected error during authentication: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed"
        )


async def get_current_active_user(
    current_user: Dict = Depends(get_current_user)
) -> Dict:
    """
    Retorna apenas usuários ativos
    Pode ser estendido para verificar status no banco de dados
    """
    # Aqui você pode adicionar lógica para verificar se o usuário está ativo no seu banco
    return current_user


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False))
) -> Optional[Dict]:
    """
    Retorna o usuário autenticado se houver token, None caso contrário
    Útil para endpoints que são públicos mas têm funcionalidades extras para usuários autenticados
    """
    if not credentials:
        return None

    try:
        # Reutiliza a lógica de get_current_user mas sem lançar exceção
        return await get_current_user(credentials)
    except HTTPException:
        return None


def require_role(allowed_roles: list[str]):
    """
    Decorator para verificar se o usuário tem uma das roles permitidas

    Usage:
        @router.get("/admin")
        async def admin_endpoint(user: Dict = Depends(require_role(["admin", "superadmin"]))):
            ...
    """
    async def role_checker(current_user: Dict = Depends(get_current_user)) -> Dict:
        user_role = current_user.get("role", "authenticated")

        if user_role not in allowed_roles:
            logger.warning(
                f"Access denied: user has role '{user_role}', required one of {allowed_roles}",
                extra={"user_id": current_user.get("id"), "required_roles": allowed_roles}
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {', '.join(allowed_roles)}"
            )

        return current_user

    return role_checker
