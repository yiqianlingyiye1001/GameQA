"""connection.py 会话整合自测：SimLink 逻辑 + 真实 UDP loopback。"""
import asyncio
import threading

from src.rludp.link import SimLink
from src.rludp.connection import Connection
from src.rludp.config import Config


def test_connection_20pct_loss():
    """20% 丢包下，Connection 两端可靠收发、按序、恰好一次。"""
    cfg = Config(rto_initial_ms=100, rto_min_ms=50,
                 rto_max_ms=1000, max_retransmit=20)
    link = SimLink(drop_rate=0.2, delay_ms=5, seed=7)

    a = Connection(link, "A", "B", config=cfg)
    b = Connection(link, "B", "A", config=cfg)

    msgs = [f"msg{i}".encode() for i in range(30)]
    for m in msgs:
        a.send(m)

    got = []
    for _ in range(1000):
        # 两端交替推进：模拟双方都在跑事件循环
        link.advance(10)
        a.sender.tick()
        b.sender.tick()
        # B 端收取并记录
        while True:
            m = b.recv()
            if m is None:
                break
            got.append(m)
        if len(got) == len(msgs) and not a.sender.unacked:
            break

    assert got == msgs                    # 恰好一次 + 按序
    assert not a.sender.unacked           # 活性：全部被确认


def test_real_udp_loopback():
    """真实 UDP loopback：两个 Connection 通过真 socket 收发。"""
    # 端口 A: 9101, B: 9102，本地回环互发
    a_sock = __import__("socket").socket(__import__("socket").AF_INET,
                                          __import__("socket").SOCK_DGRAM)
    b_sock = __import__("socket").socket(__import__("socket").AF_INET,
                                          __import__("socket").SOCK_DGRAM)
    a_sock.bind(("127.0.0.1", 9101))
    b_sock.bind(("127.0.0.1", 9102))
    a_sock.settimeout(0.05)
    b_sock.settimeout(0.05)

    # 用一个极薄的"真 socket → Channel"适配器
    import time
    class SockChannel:
        def __init__(self, sock, peer):
            self.sock = sock
            self.peer = peer
            self._cb = None
        def send(self, data,src=None,dst=None):
            self.sock.sendto(data, self.peer)
        def now(self):
            return time.monotonic() * 1000.0
        def attach(self,name, cb):
            self._cb = cb
        def poll(self):
            try:
                data, _ = self.sock.recvfrom(65535)
                self._cb(data)
            except OSError:
                pass

    a = Connection(SockChannel(a_sock, ("127.0.0.1", 9102)), "A", "B")
    b = Connection(SockChannel(b_sock, ("127.0.0.1", 9101)), "B", "A")

    a.send(b"hello-udp")
    a.send(b"world")

    got = []
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline:
        a.sender.tick()
        b.sender.tick()
        a.channel.poll()
        b.channel.poll()
        while True:
            m = b.recv()
            if m is None:
                break
            got.append(m)
        if len(got) == 2:
            break
        time.sleep(0.005)

    a_sock.close()
    b_sock.close()
    assert got == [b"hello-udp", b"world"]


if __name__ == "__main__":
    test_connection_20pct_loss()
    test_real_udp_loopback()
    print("all connection tests passed ✓")