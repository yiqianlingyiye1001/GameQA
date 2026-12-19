"""
    抽卡引擎
"""

# 如何抽卡，怎样抽卡，抽卡满足什么机制？
# 概率+软/硬保底+大保底+定轨
# 本模块是一个「纯函数状态机」：
#     (pool, state) -> (results, new_state)
# 测试样例-----

import random
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class GachaState:
    """账号在某卡池上的保底状态（对应 §6 account_gacha_state）。"""
    pity5: int = 0        # 距上次 5★ 的抽数（0~89）
    pity4: int = 0        # 距上次 4★+ 的抽数（0~9）
    guaranteed: int = 0   # 大保底：1 = 下次 5★ 必 UP（角色池）
    fate_point: int = 0   # 定轨值：0/1/2，满 2 下次 5★ 必为定轨武器（武器池）


@dataclass(frozen=True)
class GachaItem:
    """一次抽卡结果（对应 §6 gacha_record 的 star / is_up）。"""
    star: int      # 3 / 4 / 5
    name: str      # 物品名
    is_up: bool    # 5★ 是否 UP


@dataclass(frozen=True)
class Pool:
    """卡池配置（对应 §6 gacha_pool）。概率用整数权重，避免浮点误差。"""
    pool_id: str
    pool_type: str            # character / weapon / standard

    # 5★：基础 0.6% = 60，软保底从第 74 抽起每抽 +6% = +600
    base5_weight: int = 60
    soft_pity_start: int = 74
    soft_pity_step: int = 600
    hard_pity5: int = 90

    # 4★：基础 5.1% = 510，第 10 抽硬保底
    base4_weight: int = 510
    hard_pity4: int = 10

    # UP 配置
    up5_prob: float = 0.0          # 角色 0.5 / 武器 0.75 / 常驻 0
    up5_items: tuple = ()          # 5★ UP 物品
    standard5_items: tuple = ()    # 5★ 常驻物品
    up4_items: tuple = ()          # 4★ UP 物品
    standard4_items: tuple = ()    # 4★ 常驻物品
    items3: tuple = ()             # 3★ 物品
    epitomized_target: str = ""    # 武器池定轨目标

    def p5_weight(self, pity5: int) -> int:
        """5★ 命中权重（万分比，10000 = 100%）。

        - 基础 0.6% = 60
        - 软保底：第 74 抽（pity5=73）起每抽 +6% = +600
        - 硬保底：第 90 抽（pity5=89）必出 = 10000
        """
        if pity5 >= self.hard_pity5 - 1:  # 89 → 第 90 抽
            return 10000
        extra = max(0, pity5 - (self.soft_pity_start - 2))
        return min(10000, self.base5_weight + extra * self.soft_pity_step)

    def p4_weight(self, pity4: int) -> int:
        """4★+ 命中权重：基础 5.1%，第 10 抽（pity4=9）硬保底。"""
        if pity4 >= self.hard_pity4 - 1:  # 9 → 第 10 抽
            return 10000
        return self.base4_weight  # 510 = 5.1%


POOLS = {
    "character": Pool(
        pool_id="character", pool_type="character",
        up5_prob=0.5,
        up5_items=("限定五星·晨曦之剑",),
        standard5_items=("常驻五·风语者", "常驻五·雷纹", "常驻五·霜华"),
        up4_items=("限定四星·A", "限定四星·B", "限定四星·C"),
        standard4_items=("常驻四·D", "常驻四·E"),
        items3=("三星·铁卫", "三星·弓手", "三星·术士", "三星·斥候"),
    ),
    "weapon": Pool(
        pool_id="weapon", pool_type="weapon",
        up5_prob=0.75,
        up5_items=("武器·晨曦", "武器·星穹"),
        standard5_items=("常驻武·A", "常驻武·B"),
        up4_items=("四星武·A", "四星武·B"),
        standard4_items=("四星武·C",),
        items3=("三星武·X", "三星武·Y"),
        epitomized_target="武器·晨曦",   # 玩家已定轨这把武器
    ),
    "standard": Pool(
        pool_id="standard", pool_type="standard",
        up5_prob=0.0,
        up5_items=(),
        standard5_items=("常驻五·风语者", "常驻五·雷纹", "常驻五·霜华",
                         "常驻五·绯红", "常驻五·岚"),
        up4_items=(),
        standard4_items=("常驻四·D", "常驻四·E", "常驻四·F"),
        items3=("三星·铁卫", "三星·弓手", "三星·术士", "三星·斥候"),
    ),
}



def _roll_rarity(pool: Pool, state: GachaState, rng) -> int:
    """返回本次星级 3/4/5。先判 5★，再判 4★，否则 3★。"""
    if rng.randrange(10000) < pool.p5_weight(state.pity5):
        return 5
    if rng.randrange(10000) < pool.p4_weight(state.pity4):
        return 4
    return 3
def _pick_5star(pool: Pool, state: GachaState, rng) -> tuple[str, bool]:
    """决定 5★ 具体物品 + 是否 UP。返回 (item, is_up)。"""
    # 大保底（角色池）：上次歪了，这次必 UP
    if pool.pool_type == "character" and state.guaranteed:
        return rng.choice(pool.up5_items), True
    # 定轨满（武器池）：必出定轨武器
    if pool.pool_type == "weapon" and state.fate_point >= 2:
        return pool.epitomized_target, True
    # 普通 UP 判定
    if rng.random() < pool.up5_prob:
        return rng.choice(pool.up5_items), True
    # 歪了：出常驻
    return rng.choice(pool.standard5_items), False


def _after_5star(pool: Pool, state: GachaState, is_up: bool, item: str) -> GachaState:
    """5★ 命中后，更新大保底/定轨。"""
    if pool.pool_type == "character":
        # 角色池：UP 了 → guaranteed 清 0；歪了 → guaranteed 置 1
        return replace(state, guaranteed=0 if is_up else 1)
    if pool.pool_type == "weapon":
        # 武器池：出了定轨武器 → 清零；没出 → 定轨值 +1（封顶 2）
        if item == pool.epitomized_target:
            return replace(state, fate_point=0)
        return replace(state, fate_point=min(2, state.fate_point + 1))
    # 常驻池：无大保底/定轨
    return state


def _pick_4star(pool: Pool, rng) -> str:
    items = list(pool.up4_items) + list(pool.standard4_items)
    return rng.choice(items)
def _pick_item(pool: Pool, star: int, state: GachaState, rng) -> tuple[GachaItem, GachaState]:
    """按星级抽具体物品，返回 (结果, 新状态)。"""
    if star == 5:
        item, is_up = _pick_5star(pool, state, rng)
        new_state = replace(state, pity5=0, pity4=0)   # 5★ 重置两个保底
        new_state = _after_5star(pool, new_state, is_up, item)
        return GachaItem(star=5, name=item, is_up=is_up), new_state

    if star == 4:
        item = _pick_4star(pool, rng)
        # 4★：pity5 +1（没出 5★），pity4 重置
        new_state = replace(state, pity5=state.pity5 + 1, pity4=0)
        return GachaItem(star=4, name=item, is_up=False), new_state

    # 3★：两个保底都 +1
    item = rng.choice(pool.items3)
    new_state = replace(state, pity5=state.pity5 + 1, pity4=state.pity4 + 1)
    return GachaItem(star=3, name=item, is_up=False), new_state


def draw(pool_id: str, state: GachaState, times: int = 1, rng=None):
    """执行抽卡（纯函数状态机）。

    :return: (results: list[GachaItem], new_state: GachaState)
    """
    pool = POOLS[pool_id]
    rng = rng or random
    results = []
    for _ in range(times):
        star = _roll_rarity(pool, state, rng)
        item, state = _pick_item(pool, star, state, rng)
        results.append(item)
    return results, state
