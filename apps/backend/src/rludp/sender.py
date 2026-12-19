"""发送缓冲、ACK 处理、超时重传（M0.2）。"""
from dataclasses import dataclass

from .config import DEFAULT_RUDP_CONFIG
from .packet import Packet, make_data, TYPE_ACK
from .rtt import RttEstimator


@dataclass
class _UnackedEntry:
    """一个"未确认包"的账本条目。"""
    pkt: Packet          # 完整的包（重传时原样再发，序号不变）
    sent_at: float       # 最近一次发送时刻（虚拟时钟）
    retrans: int = 0     # 已重传次数


class Sender:
    def __init__(self, link, name, peer, config=None, on_dead=None):
        self.link = link                    # SimLink（虚拟网线）
        self.name = name                    # 本端名字，如 "A"
        self.peer = peer                    # 对端名字，如 "B"
        self.config = config or DEFAULT_RUDP_CONFIG
        self.rtt = RttEstimator(
            rto_initial_ms=float(self.config.rto_initial_ms),
            rto_min_ms=float(self.config.rto_min_ms),
            rto_max_ms=float(self.config.rto_max_ms),
        )
        self.next_pn = 0                    # 下一个要分配的序号
        self.unacked = {}                   # 序号 -> _UnackedEntry
        self.on_dead = on_dead              # 对端死亡回调（可选）
        self.dead = False

        # 观测计数（测试断言 + 讲解用）
        self.sent = 0                       # 首传次数
        self.retransmitted = 0              # 重传次数
        self.acked = 0                      # 已确认的包数

    # ---- 发送 ----
    def send(self, data: bytes):
        if self.dead:
            raise ConnectionError("peer dead")
        pn = self.next_pn
        self.next_pn += 1                   # 序号单调递增
        pkt = make_data(pn, data)
        self.unacked[pn] = _UnackedEntry(pkt=pkt, sent_at=self.link.now())
        self.link.send(pkt.encode(), self.name, self.peer)
        self.sent += 1
        return pn

    # ---- 接收 ACK ----
    def receive(self, pkt: Packet):
        if pkt.type != TYPE_ACK:
            return
        acked = pkt.packet_number        # 累积 ACK 语义：≤ acked 的全部确认
        now = self.link.now()

        # Karn 算法：只对"首传且未重传"的边界包采 RTT 样本
        boundary = self.unacked.get(acked)
        if boundary is not None and boundary.retrans == 0:
            self.rtt.sample(now - boundary.sent_at)

        # 累积 ACK：序号 ≤ acked 的包全部释放
        for pn in list(self.unacked):
            if pn <= acked:
                del self.unacked[pn]
                self.acked += 1

    # ---- 超时重传 ----
    def tick(self):
        """检查最老未确认包是否超时，超时则重传 + 退避。"""

        if self.dead or not self.unacked:
            return
        oldest_pn = min(self.unacked)
        entry = self.unacked[oldest_pn]
        now = self.link.now()

        if now - entry.sent_at >= self.rtt.rto:
            # 死亡检测：重传次数用尽 → 判定对端死了
            if entry.retrans >= self.config.max_retransmit:
                self.dead = True
                if self.on_dead:
                    self.on_dead(oldest_pn)
                return
            # 重传：序号不变（QUIC 核心思想）
            self.link.send(entry.pkt.encode(), self.name, self.peer)
            entry.retrans += 1
            entry.sent_at = now
            self.rtt.backoff()          # 指数退避
            self.retransmitted += 1

    # ---- 协调推进 ----
    def advance(self, ms):
        """推进虚拟时钟：先投递到期包，再检查超时。"""
        self.link.advance(ms)
        self.tick()