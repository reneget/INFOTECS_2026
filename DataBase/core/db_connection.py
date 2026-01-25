from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

db_connection_logger = logging.getLogger(__name__)

engine = create_engine("sqlite:///../../data/DB.db", connect_args={"check_same_thread": False}, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def create_tables():
    """
    Creating all tables in the DataBase
    """
    Base.metadata.create_all(bind=engine)


def get_db():
    """
    Creating DataBase connection session
    """
    db = SessionLocal()
    try:
        db_connection_logger.info(f'DataBase connection session has been created')
        yield db

    except HTTPException:
        db_connection_logger.error(f'DataBase connection went wrong', exc_info=True)
        raise
    finally:
        db_connection_logger.info(f'DataBase connection session has been closed')
        db.close()
