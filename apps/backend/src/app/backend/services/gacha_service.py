"""抽卡业务：行锁保证并发一致性。"""
import json
from sqlalchemy.orm import Session

from src.app.backend.models.gacha_record import GachaRecord
from src.app.backend.models.user_gacha_state import UserGachaState  # 新模型
from src.app.core.gacha_engine import draw, GachaState
from sqlalchemy.dialects.mysql import insert
import time


def _ensure_state_row(db, user_id, pool_id):
    """原子确保状态行存在：不存在就插入，存在则忽略（幂等，不死锁）。"""
    stmt = insert(UserGachaState).values(
        user_id=user_id, pool_id=pool_id,
        pity5=0, pity4=0, guaranteed=0, fate_point=0,
    ).on_duplicate_key_update(user_id=user_id)   # 已存在则 no-op
    db.execute(stmt)


def do_draw(db, user_id, pool_id, times, request_id=None):
    # 幂等判断（保留）
    if request_id:
        existing = db.query(GachaRecord).filter(
            GachaRecord.request_id == request_id).first()
        if existing:
            return json.loads(existing.result_json)

    # ① 先原子确保行存在（取代"先查后插"）
    # _ensure_state_row(db, user_id, pool_id)
    # db.commit()   # ← 关键：立即提交，让 upsert 落库，避免和后面的锁混在同一事务

    # ② 再锁已存在的行
    state_row = db.query(UserGachaState).filter(
        UserGachaState.user_id == user_id,
        UserGachaState.pool_id == pool_id,
    ).with_for_update().first()


    # 老用户防护
    if state_row is None:
        # 兜底：万一没初始化（老用户），才新建
        state_row = UserGachaState(user_id=user_id, pool_id=pool_id)
        db.add(state_row)
        db.flush()



    # ③ 读状态 → 抽卡 → 更新
    state = GachaState(
        pity5=state_row.pity5, pity4=state_row.pity4,
        guaranteed=state_row.guaranteed, fate_point=state_row.fate_point,
    )
    results, new_state = draw(pool_id, state, times)

    state_row.pity5 = new_state.pity5
    state_row.pity4 = new_state.pity4
    state_row.guaranteed = new_state.guaranteed
    state_row.fate_point = new_state.fate_point

    result_payload = {
        "results": [{"star": r.star, "name": r.name, "is_up": r.is_up}
                    for r in results],
        "pity5": new_state.pity5, "pity4": new_state.pity4,
        "guaranteed": new_state.guaranteed, "fate_point": new_state.fate_point,
    }
    record = GachaRecord(
        user_id=user_id, pool_id=pool_id,
        result_json=json.dumps(result_payload, ensure_ascii=False),
        pity5=new_state.pity5, pity4=new_state.pity4,
        request_id=request_id,
    )

    db.add(record)
    db.commit()

    return result_payload