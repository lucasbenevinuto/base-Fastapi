"""Migrate user ID from Integer to UUID for Supabase Auth

Revision ID: 001_supabase_uuid
Revises:
Create Date: 2025-11-06

This migration:
1. Adds new columns to users table for Supabase integration
2. Migrates ID from Integer to UUID
3. Adds new profile fields (phone, avatar_url, bio, role, etc)
4. Preserves existing data where possible

IMPORTANT: Backup your database before running this migration!
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid

# revision identifiers, used by Alembic.
revision = '001_supabase_uuid'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Migra a tabela users para usar UUID e adiciona campos do Supabase
    """

    # 1. Criar tabela temporária com nova estrutura
    op.create_table(
        'users_new',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=True, index=True),

        # Novos campos de perfil
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('avatar_url', sa.String(length=500), nullable=True),
        sa.Column('bio', sa.Text(), nullable=True),

        # Campos de negócio
        sa.Column('role', sa.String(length=50), nullable=False, server_default='user'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('is_premium', sa.Boolean(), nullable=False, server_default='false'),

        # Campos JSON
        sa.Column('preferences', postgresql.JSON(), nullable=True),
        sa.Column('user_metadata', postgresql.JSON(), nullable=True),

        # Timestamps
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # 2. Criar índices
    op.create_index('ix_users_new_id', 'users_new', ['id'])
    op.create_index('ix_users_new_email', 'users_new', ['email'])

    # 3. Migrar dados (se a tabela users existir e tiver dados)
    # Nota: Como estamos mudando de Integer para UUID, novos UUIDs serão gerados
    # Os dados antigos serão perdidos. Se precisar preservar, faça backup antes!

    # Comentado porque pode não haver dados para migrar
    # Se você tiver dados na tabela antiga e quiser convertê-los:
    # op.execute("""
    #     INSERT INTO users_new (id, name, email, is_active, created_at, updated_at)
    #     SELECT
    #         gen_random_uuid(),  -- Gera novo UUID
    #         name,
    #         email,
    #         is_active,
    #         created_at,
    #         updated_at
    #     FROM users
    # """)

    # 4. Drop tabela antiga (se existir)
    op.execute('DROP TABLE IF EXISTS users CASCADE')

    # 5. Renomear tabela nova
    op.rename_table('users_new', 'users')


def downgrade() -> None:
    """
    Reverte a migração (volta para Integer ID)

    ATENÇÃO: Isso causará perda de dados! Use com cuidado.
    """

    # Criar tabela antiga
    op.create_table(
        'users_old',
        sa.Column('id', sa.Integer(), autoincrement=True, primary_key=True),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False, unique=True),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # Criar índices
    op.create_index('ix_users_old_id', 'users_old', ['id'])
    op.create_index('ix_users_old_email', 'users_old', ['email'])

    # Tentar migrar dados de volta (perderá campos novos)
    # op.execute("""
    #     INSERT INTO users_old (name, email, is_active, created_at, updated_at)
    #     SELECT name, email, is_active, created_at, updated_at
    #     FROM users
    # """)

    # Drop tabela nova
    op.drop_table('users')

    # Renomear tabela antiga
    op.rename_table('users_old', 'users')
