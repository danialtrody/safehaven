import os
from dotenv import load_dotenv

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase


load_dotenv()


def _build_db_url() -> str:
    """Builds the async MySQL connection URL from environment variables."""
    db_user = os.getenv("DB_USER")
    db_pass = os.getenv("DB_PASS")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "3306")
    db_name = os.getenv("DB_NAME")

    return f"mysql+aiomysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"


SQLALCHEMY_DATABASE_URL = _build_db_url()


# ------------------------------
# Engine & Session
# ------------------------------
engine = create_async_engine(SQLALCHEMY_DATABASE_URL, echo=False)

async_session_maker = async_sessionmaker(engine, expire_on_commit=False)


# ------------------------------
# Declarative Base
# ------------------------------
class Base(DeclarativeBase):
    """Base class for all ORM models."""
