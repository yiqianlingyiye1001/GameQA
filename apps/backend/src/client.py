"""客户端入口：用 ReliableChannel 发请求收响应。"""
import asyncio
import json
import uuid

from rludp.api import ReliableChannel


async def request(channel, cmd, payload, timeout=2.0, retries=1):
    """带超时重试的请求：模拟弱网下客户端的【业务层重试】。

    关键：request_id 在循环【外】生成一次，重试时复用同一个 id，
    这样服务端才能识别"这是同一次抽卡"。
    """
    request_id = str(uuid.uuid4())

    for attempt in range(retries + 1):
        # 每次重试都带上【同一个】request_id
        payload_with_id = {**payload, "request_id": request_id}
        msg = json.dumps({"cmd": cmd, "payload": payload_with_id},
                         ensure_ascii=False).encode("utf-8")
        await channel.send(msg)

        try:
            reply = await asyncio.wait_for(channel.recv(), timeout=timeout)
            return json.loads(reply.decode("utf-8"))
        except asyncio.TimeoutError:
            print(f"[client] 第 {attempt+1} 次超时，业务层重试 ...")

    return {"ok": False, "error": "timeout after retries"}

async def main():
    channel = ReliableChannel()
    await channel.connect("127.0.0.1", 9001)

    # 一次抽卡，弱网下可能触发业务层重试
    result = await request(
        channel, "gacha.draw",
        {"uid": 10001, "pool_id": "character", "times": 1},
        timeout=2.0, retries=2,
    )
    print(result)
    channel.close()

if __name__ == "__main__":
    asyncio.run(main())