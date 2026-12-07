from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.config import settings

# ═══════════════════════════════════════════════════════════
# ENGINE ASYNCHRONE (pour FastAPI)
# ═══════════════════════════════════════════════════════════

async_engine = create_async_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False
)

AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# ═══════════════════════════════════════════════════════════
# ENGINE SYNCHRONE (pour scripts et migrations)
# ═══════════════════════════════════════════════════════════

sync_engine = create_engine(
    settings.SYNC_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=sync_engine)

# ═══════════════════════════════════════════════════════════
# BASE
# ═══════════════════════════════════════════════════════════

Base = declarative_base()

# ═══════════════════════════════════════════════════════════
# DÉPENDANCES
# ═══════════════════════════════════════════════════════════

async def get_async_db():
    """Dépendance async pour FastAPI"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

def get_db():
    """Dépendance sync (pour scripts)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()