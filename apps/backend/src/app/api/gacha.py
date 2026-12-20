"""抽卡命令处理：bytes → 引擎 → bytes。本课起引擎有状态，这里做状态存储。"""
import json

from ..core import gacha_engine
from ..core.gacha_engine import GachaState


# 内存态账号状态：{uid: {pool_id: GachaState}}
# 后续课换成 Redis gacha:state:{uid}（Lua 原子读改写）
_STATES: dict = {}

# 已处理的 request_id → 上次的完整响应（幂等缓存）
_PROCESSED: dict = {}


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
        request_id = payload.get("request_id")  # ← ① 取幂等键

        # ← ② 幂等判断：处理过就直接返回缓存，不碰引擎
        if request_id and request_id in _PROCESSED:
            print(f"[server] 幂等命中 request_id={request_id}，直接返回缓存")
            return _PROCESSED[request_id]

        state = _get_state(uid, pool_id)
        results, new_state = gacha_engine.draw(pool_id, state, times)
        _STATES[uid][pool_id] = new_state

        reply = _resp(True, payload={
            "results": [{"star": r.star, "name": r.name, "is_up": r.is_up}
                        for r in results],
            "pity5": new_state.pity5,
            "pity4": new_state.pity4,
            "guaranteed": new_state.guaranteed,
            "fate_point": new_state.fate_point,
        })

        # ← ③ 缓存本次响应，供重试命中
        if request_id:
            _PROCESSED[request_id] = reply

        return reply


def _resp(ok, payload=None, error=None):
    body = {"ok": ok}
    if payload is not None:
        body["payload"] = payload
    if error is not None:
        body["error"] = error
    return json.dumps(body, ensure_ascii=False).encode("utf-8")