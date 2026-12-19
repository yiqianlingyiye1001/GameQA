"""抽卡命令处理：bytes → 引擎 → bytes。本课起引擎有状态，这里做状态存储。"""
import json

from ..core import gacha_engine
from ..core.gacha_engine import GachaState


# 内存态账号状态：{uid: {pool_id: GachaState}}
# 后续课换成 Redis gacha:state:{uid}（Lua 原子读改写）
_STATES: dict = {}


def _get_state(uid, pool_id):
    return _STATES.setdefault(uid, {}).setdefault(pool_id, GachaState())


async def handle(data: bytes) -> bytes:
    try:
        req = json.loads(data.decode("utf-8"))
    except Exception:
        return _resp(False, error="bad json")

    cmd = req.get("cmd")

    if cmd == "ping":
        return _resp(True, payload={"pong": True})

    if cmd == "gacha.draw":
        payload = req.get("payload", {})
        uid = payload.get("uid", "anon")
        pool_id = payload.get("pool_id", "standard")
        times = int(payload.get("times", 1))

        state = _get_state(uid, pool_id)
        results, new_state = gacha_engine.draw(pool_id, state, times)
        _STATES[uid][pool_id] = new_state

        return _resp(True, payload={
            "results": [{"star": r.star, "name": r.name, "is_up": r.is_up}
                        for r in results],
            "pity5": new_state.pity5,       # 返回保底状态（对应 §4）
            "pity4": new_state.pity4,
            "guaranteed": new_state.guaranteed,
            "fate_point": new_state.fate_point,
        })

    return _resp(False, error=f"unknown cmd: {cmd}")


def _resp(ok, payload=None, error=None):
    body = {"ok": ok}
    if payload is not None:
        body["payload"] = payload
    if error is not None:
        body["error"] = error
    return json.dumps(body, ensure_ascii=False).encode("utf-8")