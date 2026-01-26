import logging
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

db_connection_logger = logging.getLogger(__name__)

engine_path = Path(__file__).resolve().parent.parent.parent / "data" / "DB.db"
engine = create_engine(f"sqlite:///{engine_path.as_posix()}", connect_args={"check_same_thread": False}, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def create_tables():
    Base.metadata.create_all(bind=engine)
    db_connection_logger.info('Database tables created successfully')


def get_db():
    db = SessionLocal()
    try:
        db_connection_logger.info('DataBase connection session has been created')
        yield db
    except HTTPException:
        db_connection_logger.error('DataBase connection went wrong', exc_info=True)
        raise
    finally:
        db_connection_logger.info('DataBase connection session has been closed')
        db.close()
