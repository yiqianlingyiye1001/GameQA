from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from src.app.backend.database import Base



class User(Base):
    __tablename__ = "user"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(30), nullable=False, unique=True)
    password = Column(String(100), nullable=False)
    nickname = Column(String(30))
    email = Column(String(50))
    avatar = Column(String(255))
    status = Column(Integer, default=1)
    role_id = Column(Integer, ForeignKey("user_role.role_id"), default=2)
    create_time = Column(DateTime)
    update_time = Column(DateTime)
    deleted_at = Column(DateTime)

    # TODO①：relationship 关联 UserRole，让 user.role.role_code 可用
    role = relationship("UserRole")