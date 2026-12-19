"""RTT 估计（SRTT/RTTVAR/RTO + Karn 算法，RFC 6298 风格）。"""


class RttEstimator:
    """平滑往返时间估计器。

    - sample(rtt)：采一个有效 RTT 样本，更新 SRTT/RTTVAR/RTO
    - backoff()：超时后 RTO 指数退避
    - Karn 算法：重传的包不调 sample（由 Sender 保证）
    """

    def __init__(self, rto_initial_ms=1000.0, rto_min_ms=200.0, rto_max_ms=60000.0):
        self.srtt = 0.0            # 平滑往返时间
        self.rttvar = 0.0          # 往返时间波动（方差）
        self.rto = rto_initial_ms  # 重传超时（初始 1s，来自 config）
        self.rto_min = rto_min_ms
        self.rto_max = rto_max_ms

    def sample(self, rtt_ms: float):
        """采一个有效 RTT 样本（只有"首传且被确认"的包才调这里）。"""
        if self.srtt == 0.0:
            # RFC 6298 首次测量：SRTT=R，RTTVAR=R/2
            self.srtt = rtt_ms
            self.rttvar = rtt_ms / 2.0
        else:
            # 平滑系数：alpha=1/8, beta=1/4
            self.rttvar = 0.75 * self.rttvar + 0.25 * abs(self.srtt - rtt_ms)
            self.srtt = 0.875 * self.srtt + 0.125 * rtt_ms
        # RTO = SRTT + max(G, 4*RTTVAR)，G 取 1ms
        self.rto = self._clamp(self.srtt + max(1.0, 4.0 * self.rttvar))

    def backoff(self):
        """超时后 RTO 指数退避（Karn 算法的配套）。"""
        self.rto = self._clamp(self.rto * 2.0)

    def _clamp(self, rto: float) -> float:
        return max(self.rto_min, min(self.rto_max, rto))