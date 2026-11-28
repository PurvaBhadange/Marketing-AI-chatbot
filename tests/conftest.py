import socket
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import NullPool

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.main import app

def is_database_reachable(host: str = "127.0.0.1", port: int = 5432, timeout: float = 0.5) -> bool:
    """Quick socket check to verify if PostgreSQL port is reachable in current environment."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

# Create test engine using NullPool so no connections linger across pytest event loops
test_engine = create_async_engine(
    settings.get_database_url(),
    poolclass=NullPool
)

TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

async def override_get_db():
    if not is_database_reachable():
        yield None
        return

    async with TestSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

app.dependency_overrides[get_db] = override_get_db
