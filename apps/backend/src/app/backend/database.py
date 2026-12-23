"""SQLAlchemy 引擎与 Session。"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from src.app.backend.config import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=30,
    max_overflow=50,
    pool_timeout=10,     # 拿不到连接最多等 10 秒就报错（别等 30 秒）
    pool_recycle=3600,   # 连接 1 小时回收，避免 MySQL 断开
    echo=False,
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()