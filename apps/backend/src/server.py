"""服务端入口：起可靠UDP服务端，把抽卡命令挂上去。"""
import asyncio

from rludp.api import ReliableUdpServer
from app.api import gacha


async def main():
    server = ReliableUdpServer()
    await server.serve("127.0.0.1", 9000, gacha.handle)


if __name__ == "__main__":
    print("===== server start =====")

    asyncio.run(main())