from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    # Database settings
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/imobiliaria_db"
    database_host: str = "localhost"
    database_port: int = 5432
    database_user: str = "user"
    database_password: str = "password"
    database_name: str = "imobiliaria_db"

    # Supabase settings
    supabase_url: Optional[str] = None
    supabase_key: Optional[str] = None
    supabase_service_role_key: Optional[str] = None
    supabase_jwt_secret: Optional[str] = None

    # Application settings
    debug: bool = True
    environment: str = "development"
    
    # Security settings
    allowed_hosts: List[str] = ["localhost", "127.0.0.1", "0.0.0.0"]
    cors_origins: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"]
    cors_allow_headers: List[str] = ["*"]
    
    # API settings
    api_v1_prefix: str = "/api/v1"
    project_name: str = "Imobiliária API"
    version: str = "1.0.0"
    
    # Rate limiting (requests per minute)
    rate_limit_requests: int = 100
    rate_limit_window: int = 60  # seconds

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()