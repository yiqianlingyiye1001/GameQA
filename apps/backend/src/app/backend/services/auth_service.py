"""注册/登录业务。"""
from sqlalchemy.orm import Session

from src.app.backend.models import UserGachaState
from src.app.backend.models.user import User
from src.app.backend.auth.password import hash_password, verify_password
from src.app.backend.auth.jwt_utils import create_token
from src.app.backend.config import INVITE_CODE, ADMIN_ROLE_ID, USER_ROLE_ID


def register(db: Session, username: str, password: str,
             nickname: str = None, invite_code: str = None):
    """注册：查重 → 建用户。推荐码正确则管理员，否则普通用户。"""
    if db.query(User).filter(User.username == username).first():
        return False, "用户名已存在", None

    # 推荐码匹配 → 管理员；否则（空或错误）→ 普通用户
    role_id = ADMIN_ROLE_ID if (invite_code and invite_code == INVITE_CODE) else USER_ROLE_ID

    user = User(username=username, password=hash_password(password),
                nickname=nickname, role_id=role_id)
    db.add(user)
    db.commit()
    db.refresh(user)

    # 初始化抽卡状态行（三个池子）
    for pool in ("character", "weapon", "standard"):
        db.add(UserGachaState(user_id=user.user_id, pool_id=pool))
    db.commit()

    return True, "注册成功", user


def login(db: Session, username: str, password: str):
    """登录：查用户 → 验密码 → 签 token。"""
    user = db.query(User).filter(
        User.username == username,
        User.status == 1,
        User.deleted_at.is_(None),
    ).first()
    if not user or not verify_password(password, user.password):
        return False, "用户名或密码错误", None
    token = create_token(user.user_id, user.role.role_code)
    return True, "登录成功", token