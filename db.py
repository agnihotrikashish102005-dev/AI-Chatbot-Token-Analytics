from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite - sabse simple, koi separate server setup nahi chahiye
# Project folder mein hi 'chatbot.db' file ban jaayegi
DATABASE_URL = "sqlite:///./chatbot.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Har request ke liye ek DB session deta hai, kaam khatam hone pe close kar deta hai"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
