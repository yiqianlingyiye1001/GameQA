"""幂等测试：同一个 request_id 的抽卡请求只执行一次。"""
import json
import asyncio

from src.app.api import gacha
from src.app.core.gacha_engine import GachaState


def _draw_req(uid, request_id, times=1):
    """构造一个 gacha.draw 请求的字节。"""
    payload = {"uid": uid, "pool_id": "character", "times": times,
               "request_id": request_id}
    return json.dumps({"cmd": "gacha.draw", "payload": payload}).encode("utf-8")


def test_same_request_id_executes_once():
    """同 request_id 请求两次：第二次应返回缓存，pity 只推进一次。"""
    uid = "test_uid_1"
    rid = "req-abc-123"

    # 第一次请求：正常执行
    reply1 = asyncio.run(gacha.handle(_draw_req(uid, rid)))
    body1 = json.loads(reply1)
    assert body1["ok"] is True
    pity1 = body1["payload"]["pity5"]

    # 第二次请求：同 request_id，应该命中缓存
    reply2 = asyncio.run(gacha.handle(_draw_req(uid, rid)))
    body2 = json.loads(reply2)
    pity2 = body2["payload"]["pity5"]

    # 关键断言：两次返回完全一致，且 pity 没有二次推进
    assert body1 == body2, "同 request_id 应返回完全一致的缓存结果"
    assert pity2 == pity1, f"幂等失效：pity 从 {pity1} 推进到了 {pity2}"

def test_different_request_id_executes_twice():
    """不同 request_id：必须各自执行，pity 正常推进。"""
    uid = "test_uid_2"

    reply1 = asyncio.run(gacha.handle(_draw_req(uid, "req-1")))
    pity1 = json.loads(reply1)["payload"]["pity5"]

    reply2 = asyncio.run(gacha.handle(_draw_req(uid, "req-2")))
    pity2 = json.loads(reply2)["payload"]["pity5"]

    # 两次不同的请求，pity 应该分别推进（不同结果）
    assert pity1 != pity2, f"不同 request_id 应分别推进，但都停在 {pity1}"

import pytest
from src.app.api import gacha

@pytest.fixture(autouse=True)
def reset_gacha_state():
    """每个测试前清空全局状态，避免污染。"""
    gacha._STATES.clear()
    gacha._PROCESSED.clear()
    yield
