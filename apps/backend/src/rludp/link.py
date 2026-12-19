"""SimLink 确定性虚拟网络（可靠UDP方案 §6.1）。"""
import random


class SimLink:
    """两端之间的"虚拟网线"：精确注入丢包/延迟/乱序/重复/损坏。

    确定性来源（三根支柱）：
    - 随机源 = random.Random(seed)，同 seed 必现同故障
    - 时钟 = 显式虚拟时钟 advance()，不睡真时间
    - 投递顺序 = (虚拟到达时刻, 序号) 严格排序
    """

    def __init__(self, drop_rate=0.0, delay_ms=0, reorder=0.0,
                 dup_rate=0.0, corrupt_rate=0.0, seed=None):
        self.rng = random.Random(seed)
        self.drop_rate = drop_rate      # 丢包率 0~1
        self.delay_ms = delay_ms        # 固定延迟（毫秒）
        self.reorder = reorder          # 乱序概率 0~1
        self.dup_rate = dup_rate        # 重复概率 0~1
        self.corrupt_rate = corrupt_rate  # 损坏概率 0~1

        self._now = 0.0                 # 虚拟时钟（毫秒）
        self._seq = 0                   # 全局投递序号（保证排序稳定）
        self._queue = []                # 待投递：[at, seq, dst, data]
        self._receivers = {}            # dst -> callable(data)

        # 观测计数（供测试断言，也便于讲清每种故障）
        self.dropped = 0
        self.corrupted = 0
        self.duplicated = 0
        self.reordered = 0

    # ---- 时钟与接入 ----
    def now(self) -> float:
        return self._now

    def attach(self, name, receiver):
        """receiver: callable(data: bytes)，收到包时回调。"""
        self._receivers[name] = receiver

    # ---- 发送（注入故障 + 调度） ----
    def send(self, data: bytes, src, dst):
        # 1) 丢包：直接不投递
        if self.rng.random() < self.drop_rate:
            self.dropped += 1
            return
        # 2) 损坏：翻转一个字节
        if self.rng.random() < self.corrupt_rate:
            data = self._corrupt(data)
            self.corrupted += 1
        # 3) 调度：记录虚拟到达时刻
        at = self._now + self.delay_ms
        self._queue.append([at, self._seq, dst, data])
        self._seq += 1
        # 4) 重复：多投一份
        if self.rng.random() < self.dup_rate:
            self._queue.append([at, self._seq, dst, data])
            self._seq += 1
            self.duplicated += 1
        # 5) 乱序：交换最近两个包的投递顺序
        if self.rng.random() < self.reorder and len(self._queue) >= 2:
            self._queue[-1][1], self._queue[-2][1] = self._queue[-2][1], self._queue[-1][1]
            self.reordered += 1

    def _corrupt(self, data: bytes) -> bytes:
        """翻转随机一个字节，模拟传输损坏。"""
        if not data:
            return data
        b = bytearray(data)
        i = self.rng.randrange(len(b))
        b[i] ^= 0xFF  # 与全 1 异或 = 翻转所有位
        return bytes(b)

    # ---- 推进虚拟时钟并投递 ----
    def advance(self, ms: float):
        """把虚拟时钟推进 ms，投递所有到期的包（按虚拟时间顺序）。"""
        target = self._now + ms
        while True:
            # 到期包按 (到达时刻, 序号) 排序，保证确定性
            due = sorted([e for e in self._queue if e[0] <= target],
                         key=lambda e: (e[0], e[1]))
            if not due:
                break
            e = due[0]
            self._queue.remove(e)
            self._now = e[0]
            _, _, dst, data = e
            recv = self._receivers.get(dst)
            if recv is not None:
                recv(data)
        self._now = target