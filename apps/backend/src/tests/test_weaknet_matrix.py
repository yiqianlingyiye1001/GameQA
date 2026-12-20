"""弱网场景矩阵：遍历不同故障参数，验证可靠 UDP 的不变量。"""
import pytest
from src.rludp.link import SimLink
from src.rludp.sender import Sender
from src.rludp.receiver import Receiver
from src.rludp.packet import Packet
from src.rludp.config import Config


# 场景矩阵：不同弱网条件的组合
SCENARIOS = [
    {"name": "无故障",    "drop": 0.0, "delay": 0,   "seed": 1},
    {"name": "5%丢包",    "drop": 0.05, "delay": 5,  "seed": 2},
    {"name": "20%丢包",   "drop": 0.2,  "delay": 5,  "seed": 3},
    {"name": "50ms延迟",  "drop": 0.0, "delay": 50,  "seed": 4},
    {"name": "高丢包高延迟","drop": 0.3, "delay": 50, "seed": 5},
]


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s["name"] for s in SCENARIOS])
def test_reliable_delivery_under_weaknet(scenario):
    """任意弱网条件下，消息都必须恰好一次、按序、完整送达。"""
    cfg = Config(rto_initial_ms=100, rto_min_ms=50,
                 rto_max_ms=1000, max_retransmit=50)

    link = SimLink(drop_rate=scenario["drop"],
                   delay_ms=scenario["delay"],
                   seed=scenario["seed"])

    delivered = []
    receiver = Receiver(link, "B", "A", on_deliver=delivered.append)
    sender = Sender(link, "A", "B", config=cfg)

    link.attach("A", lambda d: sender.receive(Packet.decode(d)))
    link.attach("B", receiver.receive)

    msgs = [f"msg{i}".encode() for i in range(30)]
    for m in msgs:
        sender.send(m)

    # 推进虚拟时钟直到全部确认或超时
    for _ in range(2000):
        link.advance(10)
        sender.tick()
        if not sender.unacked:
            break

    # 核心不变量：恰好一次、按序、完整、最终全部送达
    assert not sender.unacked, f"[{scenario['name']}] 有未确认消息"
    assert delivered == msgs, f"[{scenario['name']}] 送达不完整或乱序"