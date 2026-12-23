"""用户抽卡状态 ORM：每个用户每个池子固定一行，供行锁使用。"""
from sqlalchemy import Column, Integer, String, UniqueConstraint
from src.app.backend.database import Base


class UserGachaState(Base):
    __tablename__ = "user_gacha_state"

    state_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    pool_id = Column(String(30), nullable=False)

    pity5 = Column(Integer, default=0)
    pity4 = Column(Integer, default=0)
    guaranteed = Column(Integer, default=0)
    fate_point = Column(Integer, default=0)

    # 每个用户每个池子唯一一行 —— 这是行锁的关键
    __table_args__ = (
        UniqueConstraint("user_id", "pool_id", name="uk_user_pool"),
    )