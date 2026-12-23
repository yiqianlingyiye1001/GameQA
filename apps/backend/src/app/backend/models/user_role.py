from sqlalchemy import Column, Integer, String, DateTime
from src.app.backend.database import Base


class UserRole(Base):
    __tablename__ = "user_role"
    role_id = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(20), nullable=False)
    role_code = Column(String(30), nullable=False, unique=True)
    create_time = Column(DateTime)