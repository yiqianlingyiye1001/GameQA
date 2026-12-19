
"""
rludp的可调参数都在这李配置

"""

from dataclasses import dataclass

@dataclass
class Config:
    # 超时与重传
    rto_initial_ms: int = 1000
    rto_min_ms: int = 200
    rto_max_ms: int = 60_000
    max_retransmit: int = 10

    # ACK策略
    ack_policy: str = "immediate"

    # 接收端重排缓冲上线
    recv_window: int = 1024

    # 序号位数（
    pn_bits: int = 32

    # 单消息上限，规避MTU
    max_payload: int = 1300

DEFAULT_RUDP_CONFIG = Config()