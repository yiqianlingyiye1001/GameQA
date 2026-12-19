"""SimLink 确定性虚拟网络自测。"""
from src.rludp.link import SimLink


def collect(link, name="dst"):
    """把投递到 name 的包收进一个列表，供断言。"""
    box = []
    link.attach(name, box.append)
    return box


def test_delivery():
    """零故障：完美投递。"""
    link = SimLink(seed=1)
    box = collect(link)
    link.send(b"hello", "src", "dst")
    link.advance(0)
    assert box == [b"hello"]


def test_virtual_clock_delay():
    """虚拟时钟：advance 不够就不投递，够了才投递。"""
    link = SimLink(delay_ms=100, seed=1)
    box = collect(link)
    link.send(b"x", "src", "dst")
    link.advance(99)
    assert box == []                 # 还差 1ms，未投递
    link.advance(1)
    assert box == [b"x"]             # 恰好到点
    assert link.now() == 100.0


def test_drop_all():
    """drop_rate=1：全部丢弃。"""
    link = SimLink(drop_rate=1.0, seed=1)
    box = collect(link)
    for i in range(10):
        link.send(bytes([i]), "s", "d")
    link.advance(0)
    assert box == []


def test_dup():
    """dup_rate=1：每包恰好两份。"""
    link = SimLink(dup_rate=1.0, seed=1)
    box = collect(link)
    link.send(b"a", "s", "dst")
    link.advance(0)
    assert box == [b"a", b"a"]


def test_corrupt():
    """corrupt_rate=1：字节变了，长度不变。"""
    link = SimLink(corrupt_rate=1.0, seed=1)
    box = collect(link)
    link.send(b"AAAA", "s", "dst")
    link.advance(0)
    assert len(box) == 1
    assert box[0] != b"AAAA"
    assert len(box[0]) == 4


def test_reorder():
    """reorder=1：相邻两个包交换顺序。"""
    link = SimLink(reorder=1.0, delay_ms=0, seed=1)
    box = collect(link)
    link.send(b"one", "s", "dst")
    link.send(b"two", "s", "dst")
    link.advance(0)
    assert box == [b"two", b"one"]


def test_order_no_faults():
    """零故障下 100 个包严格按序投递。"""
    link = SimLink(seed=1)
    box = collect(link)
    for i in range(100):
        link.send(str(i).encode(), "s", "dst")
    link.advance(0)
    assert box == [str(i).encode() for i in range(100)]


def test_seed_determinism():
    """同 seed 必现同故障（可复现 bug 的根基）。"""
    def run():
        link = SimLink(drop_rate=0.5, corrupt_rate=0.3,
                       dup_rate=0.2, reorder=0.2, seed=7)
        box = collect(link)
        for i in range(200):
            link.send(bytes([i % 256]), "s", "d")
        link.advance(0)
        return box, link.dropped, link.corrupted, link.duplicated, link.reordered

    b1, d1, c1, u1, r1 = run()
    b2, d2, c2, u2, r2 = run()
    assert b1 == b2                                   # 投递结果一致
    assert (d1, c1, u1, r1) == (d2, c2, u2, r2)       # 故障计数也一致


if __name__ == "__main__":
    test_delivery()
    test_virtual_clock_delay()
    test_drop_all()
    test_dup()
    test_corrupt()
    test_reorder()
    test_order_no_faults()
    test_seed_determinism()
    print("all link tests passed ✓")