import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Use SQLite for the primary database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./vps_management.db"  # Use SQLite by default
)

# For SQLite, we need to add 'check_same_thread=False' to the engine options
# Add connection pooling parameters for better performance
engine = create_engine(
    DATABASE_URL, 
    echo=False,  # Set to False in production to reduce logging overhead
    future=True,
    connect_args={
        "check_same_thread": False,
        "timeout": 60       # Increase timeout for database locks
    },
    pool_pre_ping=True,    # Verify connections before use
    pool_recycle=3600,     # Recycle connections after 1 hour
    pool_size=10,          # Reduce pool size to avoid too many connections
    max_overflow=20,       # Allow up to 20 additional connections beyond pool_size
    pool_timeout=30,       # Timeout when getting connection from pool
    pool_reset_on_return="commit"  # Reset connection state when returning to pool
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    from . import models
    Base.metadata.create_all(bind=engine)
