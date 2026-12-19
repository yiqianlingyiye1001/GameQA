"""receiver.py 接收端自测 + sender/receiver 端到端配对。"""
from src.rludp.link import SimLink
from src.rludp.sender import Sender
from src.rludp.receiver import Receiver
from src.rludp.packet import Packet, make_data
from src.rludp.config import Config


def data(pn, payload=b"x"):
    return make_data(pn, payload).encode()


def test_in_order():
    """顺序到达：按序投递。"""
    link = SimLink(seed=1)
    out = []
    recv = Receiver(link, "B", "A", on_deliver=out.append)
    for pn in range(3):
        recv.receive(data(pn, f"m{pn}".encode()))
    assert out == [b"m0", b"m1", b"m2"]
    assert recv.next_expected == 3


def test_dedup():
    """重复包：只投递一次。"""
    link = SimLink(seed=1)
    out = []
    recv = Receiver(link, "B", "A", on_deliver=out.append)
    recv.receive(data(0, b"m0"))
    recv.receive(data(0, b"m0"))     # 重传导致的重复
    assert out == [b"m0"]
    assert recv.dup_dropped == 1


def test_reorder():
    """乱序到达：缓存后按序投递。"""
    link = SimLink(seed=1)
    out = []
    recv = Receiver(link, "B", "A", on_deliver=out.append)
    recv.receive(data(2, b"m2"))
    recv.receive(data(0, b"m0"))
    recv.receive(data(1, b"m1"))
    assert out == [b"m0", b"m1", b"m2"]


def test_ack_cumulative():
    """ACK 值 = next_expected - 1（连续收到的最大序号）。"""
    link = SimLink(seed=1)
    acks = []
    link.attach("A", acks.append)
    recv = Receiver(link, "B", "A")
    recv.receive(data(0))
    recv.receive(data(1))
    link.advance(0)
    decoded = [Packet.decode(a) for a in acks]
    assert [p.packet_number for p in decoded] == [0, 1]


def test_end_to_end_20pct_loss():
    """20% 丢包下，sender+receiver 配对：最终送达、恰好一次、按序。"""
    cfg = Config(rto_initial_ms=100, rto_min_ms=50,
                 rto_max_ms=1000, max_retransmit=20)
    link = SimLink(drop_rate=0.2, delay_ms=5, seed=42)

    delivered = []
    receiver = Receiver(link, "B", "A", on_deliver=delivered.append)
    sender = Sender(link, "A", "B", config=cfg)

    link.attach("A", lambda d: sender.receive(Packet.decode(d)))
    link.attach("B", receiver.receive)

    msgs = [f"msg{i}".encode() for i in range(50)]
    for m in msgs:
        sender.send(m)

    for _ in range(500):
        link.advance(10)
        sender.tick()
        if not sender.unacked:
            break

    assert not sender.unacked              # 活性：全部被确认
    assert delivered == msgs               # 恰好一次 + 按序 + 完整
    assert sender.retransmitted > 0        # 20% 丢包，必然发生过重传


if __name__ == "__main__":
    test_in_order()
    test_dedup()
    test_reorder()
    test_ack_cumulative()
    test_end_to_end_20pct_loss()
    print("all receiver tests passed ✓")