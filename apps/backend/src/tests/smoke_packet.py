"""packet.py 编解码往返自测。"""
from src.rludp.packet import (
    Packet, HEADER_SIZE, MAX_PAYLOAD,
    TYPE_DATA, TYPE_ACK,
    make_data, make_ack, make_ping,
)


def test_header_size():
    """包头必须精确 8 字节（2+1+1+4）。"""
    assert HEADER_SIZE == 8


def test_roundtrip():
    """编码再解码，字段必须逐位一致。"""
    pkt = Packet(type=TYPE_DATA, packet_number=0, payload=b"hello")
    assert Packet.decode(pkt.encode()) == pkt


def test_roundtrip_empty_payload():
    pkt = make_ack(7)                     # ACK，payload 空
    assert Packet.decode(pkt.encode()) == pkt


def test_payload_isolation():
    """payload 内容不参与包头解析，反之亦然。"""
    payload = b"\x00\xff\x10binary\x00"
    pkt = make_data(99, payload)
    got = Packet.decode(pkt.encode())
    assert got.payload == payload
    assert got.packet_number == 99


def test_reject_bad_magic():
    """magic 不匹配必须抛异常（垃圾包过滤）。"""
    import struct
    bad = struct.pack(">HBBI", 0x0000, 1, TYPE_DATA, 0)
    try:
        Packet.decode(bad)
        assert False, "should have raised"
    except ValueError as e:
        assert "magic" in str(e)


def test_reject_short():
    try:
        Packet.decode(b"\x52\x4c")
        assert False, "should have raised"
    except ValueError:
        pass


def test_reject_oversize_payload():
    try:
        make_data(1, b"x" * (MAX_PAYLOAD + 1)).encode()
        assert False, "should have raised"
    except ValueError:
        pass


def test_ping():
    pkt = make_ping()
    assert pkt.type == TYPE_DATA or pkt.type == 2   # TYPE_PING == 2
    assert Packet.decode(pkt.encode()) == pkt


if __name__ == "__main__":
    test_header_size()
    test_roundtrip()
    test_roundtrip_empty_payload()
    test_payload_isolation()
    test_reject_bad_magic()
    test_reject_short()
    test_reject_oversize_payload()
    test_ping()
    print("all packet tests passed ✓")