"""sender.py 发送端可靠机制自测。"""
from src.rludp.link import SimLink
from src.rludp.sender import Sender
from src.rludp.packet import Packet, make_ack, TYPE_DATA


def echo_ack(link, from_side, to_side):
    """模拟对端：收到 DATA 就回累积 ACK。"""
    def on_packet(data):
        pkt = Packet.decode(data)
        if pkt.type == TYPE_DATA:
            link.send(make_ack(pkt.packet_number).encode(), from_side, to_side)
    return on_packet


def wire(sender, link, on_b):
    """把 A 的收包接到 sender.receive，B 的收包接到 on_b。"""
    link.attach(sender.name, lambda d: sender.receive(Packet.decode(d)))
    link.attach(sender.peer, on_b)


def test_delivery_no_loss():
    """无丢包：send 后 ACK 回来，缓冲清空。"""
    link = SimLink(seed=1)
    sender = Sender(link, "A", "B")
    wire(sender, link, echo_ack(link, "B", "A"))

    sender.send(b"hello")
    sender.advance(0)                    # 零延迟：DATA→ACK→A 一次完成

    assert len(sender.unacked) == 0
    assert sender.acked == 1
    assert sender.retransmitted == 0     # 没丢包，不该重传


def test_cumulative_ack():
    """累积 ACK：一个 ACK(2) 确认 0,1,2 三个包。"""
    link = SimLink(seed=1)
    sender = Sender(link, "A", "B")
    received = []
    def on_b(data):
        pkt = Packet.decode(data)
        if pkt.type == TYPE_DATA:
            received.append(pkt.packet_number)
            if len(received) == 3:       # 收满 3 个，回一个 ACK(2)
                link.send(make_ack(2).encode(), "B", "A")
    wire(sender, link, on_b)

    sender.send(b"a")
    sender.send(b"b")
    sender.send(b"c")
    sender.advance(0)

    assert len(sender.unacked) == 0      # 0,1,2 全被一个 ACK 释放
    assert sender.acked == 3


def test_retransmit_on_loss():
    """丢包：首传被丢，超时重传，最终送达。序号不变。"""
    link = SimLink(seed=1)
    sender = Sender(link, "A", "B")
    seen = {"count": 0}
    def on_b(data):
        pkt = Packet.decode(data)
        if pkt.type == TYPE_DATA:
            seen["count"] += 1
            if seen["count"] == 1:       # 第一次 DATA 假装丢失（不处理）
                return
            link.send(make_ack(pkt.packet_number).encode(), "B", "A")
    wire(sender, link, on_b)

    sender.send(b"hello")
    sender.advance(0)                    # 首传 DATA 到 B，被"丢弃"
    sender.advance(1000)                 # 推进到 RTO，超时 → 重传
    sender.advance(0)                    # 重传 DATA 到 B，回 ACK，ACK 到 A

    assert seen["count"] == 2            # 首传 + 重传，共两次
    assert sender.retransmitted == 1
    assert len(sender.unacked) == 0      # 最终送达并确认


def test_karn_no_rtt_sample_on_retransmit():
    """Karn：重传的包被 ACK，不采 RTT 样本（srtt 保持 0）。"""
    link = SimLink(seed=1)
    sender = Sender(link, "A", "B")
    seen = {"count": 0}
    def on_b(data):
        pkt = Packet.decode(data)
        if pkt.type == TYPE_DATA:
            seen["count"] += 1
            if seen["count"] == 1:
                return
            link.send(make_ack(pkt.packet_number).encode(), "B", "A")
    wire(sender, link, on_b)

    sender.send(b"x")
    sender.advance(0)
    sender.advance(1000)                 # 超时重传
    sender.advance(0)                    # 重传包被 ACK

    assert sender.rtt.srtt == 0.0        # 重传的包不采样本 → srtt 仍为 0


def test_backoff():
    """指数退避：连续超时，RTO 逐次翻倍。"""
    link = SimLink(seed=1)
    sender = Sender(link, "A", "B")
    wire(sender, link, lambda d: None)   # 对端永不 ACK

    sender.send(b"x")
    sender.advance(0)
    assert sender.rtt.rto == 1000.0

    sender.advance(1000)                 # 第一次超时 → backoff
    assert sender.rtt.rto == 2000.0

    sender.advance(2000)                 # 第二次超时 → backoff
    assert sender.rtt.rto == 4000.0


def test_dead_detection():
    """死亡检测：max_retransmit 后触发 on_dead，停止重传。"""
    link = SimLink(seed=1)
    dead = []
    sender = Sender(link, "A", "B", on_dead=lambda pn: dead.append(pn))
    wire(sender, link, lambda d: None)   # 永不 ACK

    sender.send(b"x")
    sender.advance(0)

    for _ in range(50):
        sender.advance(10000)            # 大步推进，必然反复超时
        if sender.dead:
            break

    assert sender.dead is True
    assert dead == [0]                   # 死亡时最老包是 0 号


if __name__ == "__main__":
    test_delivery_no_loss()
    test_cumulative_ack()
    test_retransmit_on_loss()
    test_karn_no_rtt_sample_on_retransmit()
    test_backoff()
    test_dead_detection()
    print("all sender tests passed ✓")