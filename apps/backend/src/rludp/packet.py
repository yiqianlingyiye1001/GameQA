"""包头编解码（可靠UDP方案 §2.1）。"""
import struct

# ============ 常量 ============
MAGIC = 0x524C          # b"RL" —— 过滤垃圾包
VERSION = 1
HEADER_SIZE = 8         # 2 + 1 + 1 + 4

# ============ 包类型 ============
TYPE_DATA = 0           # 携带业务数据
TYPE_ACK = 1            # 确认（第五课用）
TYPE_PING = 2           # 心跳/保活
TYPE_FIN = 3            # 结束
TYPE_CLOSE = 4          # 关闭


MAX_PAYLOAD = 1300        # 可靠UDP方案 §一：M0 限制单消息 ≤ 1300 字节

# struct 格式：大端。> = big-endian, H = u16, B = u8, I = u32
HEADER_STRUCT = struct.Struct(">HBBI")

# 类型名 -> 数值（方便人类阅读与日志）
TYPE_NAMES = {
    TYPE_DATA: "DATA",
    TYPE_ACK: "ACK",
    TYPE_PING: "PING",
    TYPE_FIN: "FIN",
    TYPE_CLOSE: "CLOSE",
}

from dataclasses import dataclass

@dataclass(frozen=True)
class Packet:
    type: int
    packet_number: int
    payload: bytes = b""
    version: int = VERSION
    magic: int = MAGIC

    @property
    def type_name(self) -> str:
        return TYPE_NAMES.get(self.type, f"UNKNOWN({self.type})")

    def encode(self) -> bytes:
        """把包编码为字节流：header(8B) + payload。"""
        if len(self.payload) > MAX_PAYLOAD:
            raise ValueError(f"payload 超限: {len(self.payload)} > {MAX_PAYLOAD}")
        header = HEADER_STRUCT.pack(self.magic, self.version, self.type, self.packet_number)
        return header + self.payload

    @classmethod
    def decode(cls, data: bytes) -> "Packet":
        """把字节流解码为 Packet。数据不合法抛 ValueError。"""
        if len(data) < HEADER_SIZE:
            raise ValueError(f"数据太短: {len(data)} < {HEADER_SIZE}")
        magic, version, ptype, pn = HEADER_STRUCT.unpack(data[:HEADER_SIZE])
        if magic != MAGIC:
            raise ValueError(f"magic 不匹配: {magic:#x}")
        if version != VERSION:
            raise ValueError(f"版本不支持: {version}")
        payload = data[HEADER_SIZE:]
        return cls(type=ptype, packet_number=pn, payload=payload, version=version, magic=magic)

def make_data(packet_number: int, payload: bytes) -> Packet:
    return Packet(type=TYPE_DATA, packet_number=packet_number, payload=payload)

def make_ack(packet_number: int) -> Packet:
    """ACK 包的 payload 通常为空，packet_number 表示确认到哪个序号。"""
    return Packet(type=TYPE_ACK, packet_number=packet_number)

def make_ping(packet_number: int = 0) -> Packet:
    return Packet(type=TYPE_PING, packet_number=packet_number)

def make_fin(packet_number: int = 0) -> Packet:
    """FIN 包：通知对端本端要关闭连接。"""
    return Packet(type=TYPE_FIN, packet_number=packet_number)