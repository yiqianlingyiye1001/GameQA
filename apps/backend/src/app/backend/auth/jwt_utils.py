"""JWT 工具：签发 + 校验。"""
import time
import jwt

from src.app.backend.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_SECONDS


def create_token(user_id: int, role_code: str) -> str:
    """签发 token，payload 带 user_id + role_code。"""
    payload = {
        "user_id": user_id,
        "role": role_code,
        "exp": int(time.time()) + JWT_EXPIRE_SECONDS,
        "iat": int(time.time()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str):
    """校验并解析 token，失败/过期返回 None。"""
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None