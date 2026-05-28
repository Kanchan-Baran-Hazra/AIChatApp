from logging.config import fileConfig
import ssl
from pathlib import Path

from sqlalchemy import create_engine, pool
from alembic import context

from app.database.db import Base
from app.database import models
from app.core.config import Config

config = context.config

if config.config_file_name:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

BASE_DIR = Path(__file__).resolve().parent.parent

cert_path = BASE_DIR / "app" / "core" / "certs" / "tidb_ca.pem"

database_url = Config.TIDB_SYNC_URI


def run_migrations_offline():

    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():

    ssl_context = ssl.create_default_context(
        cafile=str(cert_path)
    )

    connectable = create_engine(
        database_url,
        poolclass=pool.NullPool,
        connect_args={
            "ssl": ssl_context
        }
    )

    with connectable.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()