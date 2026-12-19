"""客户端入口：用 ReliableChannel 发请求收响应。"""
import asyncio
import json

from rludp.api import ReliableChannel


async def request(channel, cmd, payload):
    msg = json.dumps({"cmd": cmd, "payload": payload}, ensure_ascii=False).encode("utf-8")
    await channel.send(msg)
    reply = await channel.recv()
    return json.loads(reply.decode("utf-8"))


async def main():
    channel = ReliableChannel()
    await channel.connect("127.0.0.1", 9000)

    print(await request(channel, "ping", {}))
    # 同一个 uid 单抽 5 次，观察 pity5 累加
    for _ in range(5):
        print(await request(channel, "gacha.draw",
                            {"uid": 10001, "pool_id": "character", "times": 1}))
    # 一次十抽
    print(await request(channel, "gacha.draw",
                        {"uid": 10001, "pool_id": "character", "times": 10}))
    channel.close()


if __name__ == "__main__":
    asyncio.run(main())