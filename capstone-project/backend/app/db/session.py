from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models.db_models import Base

engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# db: create all tables on startup (swap for Alembic migrations in prod) --
def init_db():
    Base.metadata.create_all(bind=engine)

# db: FastAPI dependency that yields a scoped session ----------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()