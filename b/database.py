from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine import Engine
from sqlalchemy import event

# -------------------------------------------------
# DATABASE CONFIG
# -------------------------------------------------

DATABASE_URL = "postgresql+psycopg2://postgres:anusha@localhost:5432/f"

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    future=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# -------------------------------------------------
# DB SESSION DEPENDENCY
# -------------------------------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------------------------------------------
# OPTIONAL: LOG DB CONNECTION (SAFE)
# -------------------------------------------------

@event.listens_for(Engine, "connect")
def connect(dbapi_connection, connection_record):
    print("✅ PostgreSQL database connected successfully")
