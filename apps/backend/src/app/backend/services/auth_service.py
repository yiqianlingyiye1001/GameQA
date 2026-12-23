"""注册/登录业务。"""
from sqlalchemy.orm import Session

from src.app.backend.models import UserGachaState
from src.app.backend.models.user import User
from src.app.backend.auth.password import hash_password, verify_password
from src.app.backend.auth.jwt_utils import create_token


def register(db: Session, username: str, password: str, nickname: str = None):
    """注册：查重 → 建用户。返回 (ok, message, user)。"""
    if db.query(User).filter(User.username == username).first():
        return False,"用户名已存在",None
    user = User(username=username, password=hash_password(password),
                nickname=nickname, role_id=2)
    db.add(user)
    db.commit()
    db.refresh(user)

    for pool in ("character", "weapon", "standard"):
        db.add(UserGachaState(user_id=user.user_id, pool_id=pool))
    db.commit()
    return True, "注册成功", user


def login(db: Session, username: str, password: str):
    """登录：查用户 → 验密码 → 签 token。返回 (ok, message, token)。"""
    user = db.query(User).filter(
        User.username == username,
        User.status == 1,
        User.deleted_at.is_(None),
    ).first()
    if not user or not verify_password(password, user.password):
        return False, "用户名或密码错误", None
    token = create_token(user.user_id, user.role.role_code)
    return True, "登录成功", token
