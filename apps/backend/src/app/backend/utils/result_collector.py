"""
结果收集器：解析 allure 的 result.json，产出结构化汇总。

"""
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPS_PATH = os.path.join(BASE_DIR, "temps")


def _list_result_files(temps_dir):
    """列出 temps 目录下所有 -result.json 文件的绝对路径。"""
    files = []
    for fn in os.listdir(temps_dir):
        if fn.endswith("-result.json"):
            files.append(os.path.join(temps_dir,fn))
    return files


def _read_result(path):
    """读单个 result.json，返回 dict。读失败返回 None（容错）。"""
    try:
        with open(path,"r",encoding="utf-8") as f:
            return json.load(f)
    except (OSError,json.JSONDecodeError):
        return None


def collect(temps_dir=TEMPS_PATH):
    """核心：读所有 result.json，汇总成结构化报告 dict。"""
    files = _list_result_files(temps_dir)

    stats = {"passed": 0, "failed": 0, "broken": 0,
             "skipped": 0, "unknown": 0}
    failed_cases = []
    total_duration = 0

    for path in files:
        item = _read_result(path)
        if item is None:
            continue                       # 读坏的跳过

        status = item.get("status", "unknown")

        # TODO③：把 status 计入 stats（用 stats.get(status) 兼容未知状态）
        stats[status] = stats.get(status,0)+1

        start = item.get("start")
        stop = item.get("stop")
        if start is not None and stop is not None:
            total_duration += (stop - start)

        # TODO⑤：失败/损坏的用例，收集 name + message
        details = item.get("statusDetails") or {}
        message = details.get("message", "")

        if status in ("failed", "broken"):
            failed_cases.append({
                "name": item.get("name"),
                "message": (item.get("statusDetails") or {}).get("message", ""),
            })

    total = sum(stats.values())
    return {
        "total": total,
        **stats,
        "pass_rate": round(stats["passed"] / total * 100, 2) if total else 0.0,
        "total_duration_ms": total_duration,
        "avg_duration_ms": total_duration // total if total else 0,
        "failed_cases": failed_cases,
    }


def to_json(report, indent=2):
    """把报告 dict 转成好看的 JSON 字符串。"""
    return json.dumps(report, ensure_ascii=False, indent=indent)


if __name__ == "__main__":
    # 自测入口：直接 python utils/result_collector.py 就能看结果
    print(to_json(collect()))
