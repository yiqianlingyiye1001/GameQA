"""抽卡引擎冒烟测试：固定 seed 验证保底/大保底/定轨。"""
import random
from src.app.core.gacha_engine import (
    Pool, POOLS, GachaState, draw, _pick_5star,
)

def test_weight_boundary():
    """软保底/硬保底的权重边界（直接测公式，不依赖随机）。"""
    pool = POOLS["character"]
    assert pool.p5_weight(0) == 60        # 第 1 抽 0.6%
    assert pool.p5_weight(72) == 60       # 第 73 抽仍是 0.6%
    assert pool.p5_weight(73) == 660      # 第 74 抽软保底 6.6%
    assert pool.p5_weight(88) == 9660     # 第 89 抽 96.6%
    assert pool.p5_weight(89) == 10000    # 第 90 抽硬保底 100%
    assert pool.p4_weight(9) == 10000     # 第 10 抽硬保底 4★+


def test_hard_pity_liveness():
    """活性不变量：900 抽至少出 10 个 5★（因为最多 90 抽必出一次）。"""
    results, _ = draw("standard", GachaState(), times=900, rng=random.Random(42))
    five = [r for r in results if r.star == 5]
    assert len(five) >= 10, f"5★ 数量异常: {len(five)}"


def test_state_invariant():
    """状态不变量：任意抽 1000 次，pity5 永不超过 89，pity4 永不超过 9。"""
    state = GachaState()
    rng = random.Random(1)
    for _ in range(1000):
        _, state = draw("character", state, times=1, rng=rng)
        assert state.pity5 <= 89, f"pity5 溢出: {state.pity5}"
        assert state.pity4 <= 9, f"pity4 溢出: {state.pity4}"


def test_guarantee_flag():
    """大保底：guaranteed=1 时 5★ 必 UP。"""
    pool = POOLS["character"]
    item, is_up = _pick_5star(pool, GachaState(guaranteed=1), random.Random(1))
    assert is_up is True
    assert item in pool.up5_items


def test_fate_point():
    """定轨：fate_point=2 时 5★ 必为定轨武器。"""
    pool = POOLS["weapon"]
    item, is_up = _pick_5star(pool, GachaState(fate_point=2), random.Random(1))
    assert item == pool.epitomized_target


if __name__ == "__main__":
    test_weight_boundary()
    test_hard_pity_liveness()
    test_state_invariant()
    test_guarantee_flag()
    test_fate_point()
    print("all smoke tests passed ✓")