"""用户相关请求/响应模型。"""
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    password: str = Field(..., min_length=6, max_length=72)  # bcrypt 72 上限
    nickname: str | None = None
    invite_code: str | None = None


class LoginRequest(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    user_id: int
    username: str
    nickname: str | None = None
    role_id: int

    class Config:
        from_attributes = True   # 允许从 ORM 对象直接转换