"""抽卡相关请求/响应模型。"""
from pydantic import BaseModel


class DrawRequest(BaseModel):
    pool_id: str = "character"      # character / weapon / standard
    times: int = 1                  # 抽卡次数


class DrawResponse(BaseModel):
    ok: bool
    results: list          # 抽卡结果列表
    pity5: int
    pity4: int
    guaranteed: int
    fate_point: int