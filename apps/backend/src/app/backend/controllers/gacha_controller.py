"""抽卡 Controller（薄层，鉴权）。"""
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.app.backend.database import get_db
from src.app.backend.auth.dependencies import get_current_user
from src.app.backend.schemas.gacha import DrawRequest
from src.app.backend.services import gacha_service

router = APIRouter(prefix="/api/gacha", tags=["gacha"])


@router.post("/draw")
def draw(req: DrawRequest,
         user=Depends(get_current_user),
         db: Session = Depends(get_db)):
    """抽卡：鉴权 → 调 service。request_id 自动生成，用于幂等。"""
    request_id = str(uuid.uuid4())
    result = gacha_service.do_draw(
        db, user.user_id, req.pool_id, req.times, request_id)
    return {"ok": True, **result}