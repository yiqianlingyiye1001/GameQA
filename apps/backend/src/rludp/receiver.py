"""接收端：去重、重排缓冲、按序投递、ACK 生成（M0.3）。"""
from .packet import Packet, TYPE_DATA, make_ack


class Receiver:
    def __init__(self, link, name, peer, on_deliver=None, config=None):
        self.link = link                    # SimLink（虚拟网线）
        self.name = name                    # 本端名字，如 "B"
        self.peer = peer                    # 对端名字，如 "A"
        self.on_deliver = on_deliver        # 按序投递回调：payload -> None
        self.next_expected = 0              # 下一个期望的序号
        self.buffer = {}                    # 乱序暂存：pn -> payload
        self.delivered = 0                  # 已按序投递计数
        self.dup_dropped = 0                # 重复丢弃计数
        self.acks_sent = 0                  # 已发 ACK 计数

    def receive(self, data: bytes):
        pkt = Packet.decode(data)
        if pkt.type != TYPE_DATA:
            return
        pn = pkt.packet_number

        if pn < self.next_expected:
            self.dup_dropped += 1            # ① 去重
            print(f"[server] dup drop pn={pn} expected={self.next_expected}")  # 临时加
        elif pn > self.next_expected:
            self.buffer[pn] = pkt.payload    # ② 乱序缓存
        else:
            self._deliver(pkt.payload)       # ③ 按序投递
            self._flush()                    #    连续推进

        self._ack()                          # ④ 回 ACK

    def _deliver(self, payload):
        self.delivered += 1
        self.next_expected += 1          # 投递一个，期望值推进一格
        if self.on_deliver:
            self.on_deliver(payload)

    def _flush(self):
        """投递 next_expected 后，把 buffer 里已补齐的连续包也投出去。"""
        while self.next_expected in self.buffer:
            self._deliver(self.buffer.pop(self.next_expected))

    def _ack(self):
        ack = self.next_expected - 1
        if ack >= 0:
            self.link.send(make_ack(ack).encode(), self.name, self.peer)
            self.acks_sent += 1