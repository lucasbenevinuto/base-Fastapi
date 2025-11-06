from supabase import create_client, Client
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def get_supabase_client() -> Client:
    """
    Get Supabase client with anon key (public key)
    Use this for client-side operations
    """
    if not settings.supabase_url or not settings.supabase_key:
        logger.error("Supabase credentials not configured")
        raise ValueError("Supabase URL and key must be configured")

    return create_client(
        settings.supabase_url,
        settings.supabase_key
    )


def get_supabase_admin_client() -> Client:
    """
    Get Supabase client with service role key (admin key)
    Use this for server-side operations that bypass RLS
    """
    if not settings.supabase_url or not settings.supabase_service_role_key:
        logger.error("Supabase admin credentials not configured")
        raise ValueError("Supabase URL and service role key must be configured")

    return create_client(
        settings.supabase_url,
        settings.supabase_service_role_key
    )
