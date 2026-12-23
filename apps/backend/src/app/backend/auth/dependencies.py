"""鉴权依赖：从 Authorization 头解析当前登录用户。"""
from fastapi import HTTPException, Depends, Header
from sqlalchemy.orm import Session

from src.app.backend.database import get_db
from src.app.backend.models.user import User
from src.app.backend.auth.jwt_utils import decode_token


def get_current_user(authorization: str = Header(None),
                     db: Session = Depends(get_db)) -> User:
    """解析 Bearer token → 查用户。未登录/无效/禁用 都抛 401。"""
    # ① 解析 "Bearer xxx" 格式
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "未登录")
    token = authorization[len("Bearer "):]

    # ② 解码 token
    payload = decode_token(token)
    if not payload:
        raise HTTPException(401, "token 无效或已过期")

    # ③ 查用户（过滤禁用 + 软删除）
    user_id = payload.get("user_id")
    user = db.query(User).filter(
        User.user_id == user_id,
        User.status == 1,
        User.deleted_at.is_(None),
    ).first()
    if not user:
        raise HTTPException(401, "用户不存在或已被禁用")

    return user