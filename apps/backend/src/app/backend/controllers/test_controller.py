"""测试执行 Controller（薄层，管理鉴权）。"""
from fastapi import APIRouter, Depends

from src.app.backend.auth.dependencies import get_current_user
from src.app.backend.services import test_service

router = APIRouter(prefix="/api/test", tags=["test"])


@router.post("/run")
def run(user=Depends(get_current_user)):
    """触发回归测试（仅登录用户，管理鉴权后续加强）。"""
    # 可选：校验 user.role.role_code == "admin"
    return test_service.run_tests()


@router.get("/report")
def report(user=Depends(get_current_user)):
    """返回最近一次测试结果。"""
    return test_service.get_report()