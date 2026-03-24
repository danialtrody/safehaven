import os
from urllib.parse import quote_plus

from dotenv import load_dotenv

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase


load_dotenv()


def _build_db_url() -> str:
    """Builds the async MySQL connection URL from environment variables.

    When O_SYSTEM=mac, uses a Unix socket (default /tmp/mysql.sock), typical for Homebrew MySQL.
    Otherwise uses TCP (DB_HOST / DB_PORT).
    """
    db_user = os.getenv("DB_USER", "")
    db_pass = os.getenv("DB_PASS", "")
    db_name = os.getenv("DB_NAME", "")
    user_q = quote_plus(db_user)
    pass_q = quote_plus(db_pass)

    if os.getenv("O_SYSTEM", "").lower() == "mac":
        socket_path = os.getenv("MYSQL_UNIX_SOCKET", "/tmp/mysql.sock")
        sock_q = quote_plus(socket_path)
        return f"mysql+aiomysql://{user_q}:{pass_q}@/{db_name}?unix_socket={sock_q}"

    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "3306")
    return f"mysql+aiomysql://{user_q}:{pass_q}@{db_host}:{db_port}/{db_name}"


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
