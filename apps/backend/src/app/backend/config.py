"""配置：数据库连接、JWT。"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[3] / ".env")

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "xzero")

DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)

JWT_SECRET = os.getenv("JWT_SECRET", "11111111111111111111111111111111")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_SECONDS = 3600 * 24

INVITE_CODE = os.getenv("INVITE_CODE", "miHoYo2026")
ADMIN_ROLE_ID = 3
USER_ROLE_ID = 2