import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 🔄 OLD POSTGRESQL LINE COMED OUT:
# DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/lintasan_seta_hr")

# ⚡ NEW LIGHTWEIGHT SQLITE SHORTCUT:
DATABASE_URL = "sqlite:///./lintasan_seta_hr.db"

# Create the engine (Note: connect_args is only needed for SQLite)
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}, 
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()