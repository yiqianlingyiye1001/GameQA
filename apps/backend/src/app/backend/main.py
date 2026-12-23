"""FastAPI 入口：组装所有 controller。"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from src.app.backend.database import Base, engine, SessionLocal
from src.app.backend.controllers import auth_controller, gacha_controller, test_controller

from src.app.backend.models import UserRole

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时建表 + 种入角色（admin / user）
    import src.app.backend.models as _models  # 注册所有 ORM
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(UserRole).count() == 0:
            db.add_all([
                UserRole(role_name="管理员", role_code="admin"),
                UserRole(role_name="普通用户", role_code="user"),
            ])
            db.commit()
    yield

app = FastAPI(title="GameQA HTTP Server", version="1.0", lifespan=lifespan)

# 跨域（前端 Vue 端口不同时需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # 生产环境要收紧
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载路由
app.include_router(auth_controller.router)
app.include_router(gacha_controller.router)
app.include_router(test_controller.router)

@app.get("/")
def root():
    return {"ok": True, "service": "GameQA HTTP Server"}