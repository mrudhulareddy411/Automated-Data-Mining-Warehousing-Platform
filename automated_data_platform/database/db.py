from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from config import Config
import os

os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)

engine = create_engine(
    Config.SQLALCHEMY_DATABASE_URI,
    connect_args={"check_same_thread": False},
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db_session():
    """Returns a new SQLAlchemy session."""
    session = SessionLocal()
    try:
        return session
    except Exception:
        session.close()
        raise

def get_connection():
    """Returns raw connection for pandas read_sql/to_sql."""
    return engine.connect()
