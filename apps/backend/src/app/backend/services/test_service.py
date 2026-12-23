"""测试执行业务：触发 pytest + 解析结果。"""
import subprocess
import sys
from pathlib import Path

from src.app.backend.utils.result_collector import collect   # 复用主线B
import os

# test_genshen 的根目录（改成你的实际路径）
TEST_ROOT = Path(os.getenv("TEST_ROOT", "/app/test_genshen"))


def run_tests(marker: str = "not api"):
    """触发 pytest 子进程，跑完返回结构化结果。"""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-m", marker,
         "--alluredir=temps", "--clean-alluredir"],
        cwd=TEST_ROOT,
        capture_output=True,
        text=True,
    )
    return collect(TEST_ROOT / "temps")


def get_report():
    """返回最近一次测试的结构化结果。"""
    return collect(TEST_ROOT / "temps")