from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Text
from src.app.backend.database import Base


class GachaRecord(Base):
    __tablename__ = "gacha_record"

    record_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.user_id"), nullable=False)
    pool_id = Column(String(30), nullable=False)
    result_json = Column(Text, nullable=False)   # ← VARCHAR(500) 改成 Text
    pity5 = Column(Integer, default=0)
    pity4 = Column(Integer, default=0)
    request_id = Column(String(64), index=True)
    create_time = Column(DateTime, server_default=func.now())