from sqlalchemy import create_engine, Column, Integer, String, LargeBinary, DateTime, Boolean, Float, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import os
from datetime import datetime
from dotenv import load_dotenv
from typing import Optional
from urllib.parse import quote_plus

# Create uploads directory if it doesn't exist
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load environment variables from .env file
load_dotenv()

def get_database_url() -> str:
    """Construct database URL from environment variables"""
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "defaultdb")
    
    if not all([db_user, db_password, db_host]):
        raise ValueError("Missing required database configuration in environment variables")
    
    # URL-encode the password to handle special characters
    encoded_password = quote_plus(db_password)
    
    return f"postgresql://{db_user}:{encoded_password}@{db_host}:{db_port}/{db_name}"

# Get database URL from environment or use the constructed one
DATABASE_URL = os.getenv("DATABASE_URL") or get_database_url()

# Create SQLAlchemy engine with connection pooling and SSL
engine = create_engine(
    DATABASE_URL,
    pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
    max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")),
    pool_timeout=int(os.getenv("DB_POOL_TIMEOUT", "30")),
    pool_recycle=int(os.getenv("DB_POOL_RECYCLE", "300")),
    pool_pre_ping=os.getenv("DB_POOL_PRE_PING", "true").lower() == "true",
    connect_args={
        "sslmode": os.getenv("DB_SSL_MODE", "require"),
        "connect_timeout": int(os.getenv("DB_CONNECT_TIMEOUT", "30"))
    } if os.getenv("DB_SSL_MODE", "require") != "disable" else {}
)

# Create declarative base
Base = declarative_base()

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database"""
    try:
        # Test the database connection first
        with engine.connect() as conn:
            # Create all tables if they don't exist
            Base.metadata.create_all(bind=engine)
            print("Database tables created successfully")
    except Exception as e:
        print(f"Error initializing database: {e}")
        raise